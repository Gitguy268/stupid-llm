"""Fine-tune SmolLM2-135M-Instruct on data/, optionally with fewer layers. Runs on CUDA, a Mac or the CPU; cloud.py runs it on Modal.

usage: train.py OUT --layers 20 [--data data] [--epochs 2]
"""
import argparse, json, math, random, shutil, time
from pathlib import Path

import torch
from torch.nn.functional import cross_entropy
from transformers import AutoModelForCausalLM
from tokenizers import Tokenizer

ap = argparse.ArgumentParser()
ap.add_argument("out", type=Path)
ap.add_argument("--base", type=Path, default=Path("models/base"))
ap.add_argument("--data", type=Path, default=Path("data"))
ap.add_argument("--layers", type=int, default=30)
ap.add_argument("--epochs", type=int, default=3)
ap.add_argument("--batch", type=int, default=32)
ap.add_argument("--lr", type=float, default=2e-4)
args = ap.parse_args()
# The base template adds a system turn that names the bot SmolLM. Without it, prompts are shorter too.
TEMPLATE = ("{% for message in messages %}{{'<|im_start|>' + message['role'] + '\n' + message['content'] + '<|im_end|>' + '\n'}}{% endfor %}"
            "{% if add_generation_prompt %}{{ '<|im_start|>assistant\n' }}{% endif %}")
tok = Tokenizer.from_file(str(args.base / "tokenizer.json"))
rng = random.Random(0)
torch.manual_seed(0)
PIECE = 2048 if torch.backends.mps.is_available() else 8192  # tokens at once
device = "cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu"


def encode(messages):
    """Token ids and a mask that is 1 only on what the bot says, including its end token."""
    ids, mask = [], []
    for m in messages:
        head = tok.encode(f"<|im_start|>{m['role']}\n", add_special_tokens=False).ids
        body = tok.encode(m["content"] + "<|im_end|>", add_special_tokens=False).ids
        tail = tok.encode("\n", add_special_tokens=False).ids
        ids += head + body + tail
        mask += [0] * len(head) + [int(m["role"] == "assistant")] * len(body) + [0] * len(tail)
    return ids[:384], mask[:384]


def load(split):
    return [encode(json.loads(x)["messages"]) for x in (args.data / f"{split}.jsonl").read_text().split("\n") if x]


def batches(rows, shuffle):
    rows = sorted(rows, key=lambda r: len(r[0]) + (rng.random() * 8 if shuffle else 0))
    groups = [rows[i:i + args.batch] for i in range(0, len(rows), args.batch)]
    if shuffle:
        rng.shuffle(groups)
    for g in groups:
        size = 32 * math.ceil(max(len(i) for i, _ in g) / 32)  # few different sizes, or a Mac runs out of memory
        yield (torch.tensor([row[k] + [0] * (size - len(row[k])) for row in g], device=device) for k in (0, 1))


def loss(net, x, m):
    """Padding is at the end and not scored, so it needs no attention mask. Word scores are only computed where the bot speaks."""
    spoken = m[:, 1:].flatten().nonzero().squeeze(1)
    with torch.autocast(device, torch.bfloat16, enabled=device == "cuda" and torch.cuda.is_bf16_supported(including_emulation=False)):
        hidden = net.model(input_ids=x[:, :-1], use_cache=False).last_hidden_state.flatten(0, 1)[spoken]
        logits = net.lm_head(hidden)
    return cross_entropy(logits.float(), x[:, 1:].flatten()[spoken])


@torch.no_grad()
def validate(net, rows):
    net.eval()
    total = [(loss(net, a, b).item(), b[:, 1:].sum().item()) for x, m in batches(rows, False) for a, b in zip(x.split(8), m.split(8))]
    return sum(a * b for a, b in total) / sum(b for _, b in total)


net = AutoModelForCausalLM.from_pretrained(args.base, dtype=torch.float32)
keep = list(range(net.config.num_hidden_layers))
if args.layers < len(keep):
    keep = [round(i * (len(keep) - 1) / (args.layers - 1)) for i in range(args.layers)]
    net.model.layers = torch.nn.ModuleList(net.model.layers[i] for i in keep)
    net.config.num_hidden_layers = args.layers
    if getattr(net.config, "layer_types", None):
        net.config.layer_types = [net.config.layer_types[i] for i in keep]
net.to(device)
train, dev = load("train"), load("validation")
steps, warm = args.epochs * math.ceil(len(train) / args.batch), 100
opt = torch.optim.AdamW(net.parameters(), lr=args.lr, weight_decay=0.01)
schedule = torch.optim.lr_scheduler.LambdaLR(opt, lambda n: min(1, (n + 1) / warm) * (0.05 + 0.95 * (1 + math.cos(math.pi * n / steps)) / 2))
params = sum(p.numel() for p in net.parameters())
print(f"{params:,} parameters, {len(train)} rows, {steps} steps, untrained loss {validate(net, dev):.3f}", flush=True)
best, n, t0, running = math.inf, 0, time.time(), 0.0
for epoch in range(1, args.epochs + 1):
    net.train()
    for x, m in batches(train, True):
        size, total = max(1, PIECE // x.shape[1]), m[:, 1:].sum()  # long batches go through in pieces, the result is the same
        for a, b in zip(x.split(size), m.split(size)):
            value = loss(net, a, b) * b[:, 1:].sum() / total
            value.backward()
            running += value.item()
        torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0)
        opt.step()
        opt.zero_grad()
        schedule.step()
        n += 1
        if n % 100 == 0:
            print(f"{n}/{steps} loss {running / 100:.3f} {time.time() - t0:.0f}s", flush=True)
            running = 0.0
        if device == "mps" and n % 20 == 0:
            torch.mps.empty_cache()
    score = validate(net, dev)
    print(f"epoch {epoch} validation {score:.3f}", flush=True)
    assert math.isfinite(score)
    if score < best:
        best = score
        saved = {k: v.detach().to("cpu", torch.bfloat16, copy=True) for k, v in net.state_dict().items()}
net.to("cpu", torch.bfloat16).load_state_dict(saved)
net.save_pretrained(args.out)
for f in ("tokenizer.json", "special_tokens_map.json", "vocab.json", "merges.txt"):
    shutil.copyfile(args.base / f, args.out / f)
tc = json.loads((args.base / "tokenizer_config.json").read_text())
tc["chat_template"] = TEMPLATE
(args.out / "tokenizer_config.json").write_text(json.dumps(tc, indent=2) + "\n")
(args.out / "training.json").write_text(json.dumps({"parameters": params, "kept_layers_of_base": keep, "rows": len(train), "epochs": args.epochs, "batch": args.batch,
                                                    "lr": args.lr, "validation_loss": best, "seconds": round(time.time() - t0)}, indent=2) + "\n")
