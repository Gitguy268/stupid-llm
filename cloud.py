"""The two jobs that run on Modal: the teacher (Qwen4-35B-A3B, asked by make_data.py and eval.py) and the training.

modal deploy cloud.py                      then the teacher starts when it is asked something
modal run cloud.py::fetch                  once, to store the teacher
modal run cloud.py --layers 30,20,15       trains one model per number into runs/
"""
from pathlib import Path

import modal

MODEL, REV = "Qwen/Qwen4-35B-A3B-FP8", "96ea0a8503cae69ab63ba4710bce595e50d2998e"
DIR = "/store/qwen4-fp8"
app = modal.App("stupid-llm")
volume = modal.Volume.from_name("stupid-llm-teacher", create_if_missing=True)
fetcher = modal.Image.debian_slim(python_version="3.12").pip_install("huggingface_hub")
server = modal.Image.from_registry("vllm/vllm-openai:qwen4", setup_dockerfile_commands=[
    "RUN ln -sf $(command -v python3) /usr/local/bin/python"]).entrypoint([])


@app.function(image=fetcher, volumes={"/store": volume}, timeout=3600, cpu=4, memory=8192)
def fetch():
    from huggingface_hub import snapshot_download

    snapshot_download(MODEL, revision=REV, local_dir=DIR, max_workers=16)
    volume.commit()


@app.cls(image=server, gpu="H100", volumes={"/store": volume}, cpu=8, memory=49152, timeout=1500,
         startup_timeout=1200, scaledown_window=300, max_containers=1)
class Teacher:
    @modal.enter()
    def start(self):
        import shutil, subprocess, time, urllib.request

        # Keep the compiled GPU kernels: building them takes minutes on every start.
        Path("/store/cache").mkdir(exist_ok=True)
        shutil.rmtree("/root/.cache", ignore_errors=True)
        Path("/root/.cache").symlink_to("/store/cache")
        self.proc = subprocess.Popen(
            ["vllm", "serve", DIR, "--served-model-name", "teacher", "--trust-remote-code", "--max-model-len", "8192",
             "--max-num-seqs", "512", "--gpu-memory-utilization", "0.92", "--disable-flashinfer-autotune"])
        while True:
            try:
                urllib.request.urlopen("http://localhost:8000/health", timeout=2)
                volume.commit()
                return
            except OSError:
                assert self.proc.poll() is None, "vLLM stopped during startup"
                time.sleep(2)

    @modal.method()
    def ask(self, prompts, max_tokens=200, temperature=0.9, presence_penalty=0.6, effort="none"):
        """One answer per prompt, None for a request that failed."""
        import json, urllib.request
        from concurrent.futures import ThreadPoolExecutor

        def one(p):
            body = {"model": "teacher", "messages": p if isinstance(p, list) else [{"role": "user", "content": p}],
                    "max_tokens": max_tokens, "temperature": temperature, "top_p": 0.95, "presence_penalty": presence_penalty,
                    "reasoning_effort": effort}
            req = urllib.request.Request("http://localhost:8000/v1/chat/completions", json.dumps(body).encode(),
                                         {"Content-Type": "application/json"})
            try:
                return (json.load(urllib.request.urlopen(req, timeout=600))["choices"][0]["message"]["content"] or "").split("</think>")[-1].strip()
            except Exception as e:
                print("failed:", repr(e), getattr(e, "read", lambda: b"")()[:300])
                return None

        with ThreadPoolExecutor(512) as pool:
            return list(pool.map(one, prompts))


trainer = (modal.Image.debian_slim(python_version="3.12").pip_install("torch==2.9.1", "transformers==4.57.6", "numpy", "datasets")
           .add_local_file("train.py", "/root/train.py").add_local_dir("models/base", "/root/models/base"))


@app.function(image=trainer, gpu="A100", timeout=1800, memory=16384)
def train(data, layers, epochs):
    """Cutting layers breaks the model, so a shorter one first gets its English back on SmolLM2's own chat data."""
    import json, subprocess

    def run(*args):
        subprocess.run(["python", "train.py", *map(str, args)], cwd="/root", check=True)

    for name, text in data.items():
        Path("/root/data").mkdir(exist_ok=True)
        Path("/root/data", name).write_text(text)
    base = "models/base"
    if layers < 30:
        from datasets import load_dataset

        rows = load_dataset("HuggingFaceTB/smol-smoltalk", split="train").shuffle(seed=0).select(range(200000))["messages"]
        rows = [r for r in rows if sum(len(m["content"]) for m in r) < 1600 and not any(m["role"] == "system" for m in r)]
        Path("/root/chat").mkdir()
        for name, part in (("validation", rows[:500]), ("train", rows[500:120500])):
            Path("/root/chat", name + ".jsonl").write_text("".join(json.dumps({"messages": r}) + "\n" for r in part))
        run("healed", "--data", "chat", "--layers", layers, "--epochs", 1, "--batch", 64, "--lr", 6e-4)
        base = "healed"
    run("out", "--base", base, "--layers", layers, "--epochs", epochs)
    return {p.name: p.read_bytes() for p in Path("/root/out").iterdir()}


@app.local_entrypoint()
def main(layers: str = "30,20,15", epochs: int = 2, tag: str = ""):
    data = {f"{s}.jsonl": Path("data", f"{s}.jsonl").read_text() for s in ("train", "validation")}
    counts = [int(x) for x in layers.split(",")]
    for n, files in zip(counts, train.starmap([(data, n, epochs) for n in counts])):
        out = Path("runs", f"{n}{tag}")
        out.mkdir(parents=True, exist_ok=True)
        for name, content in files.items():
            (out / name).write_bytes(content)
        print("saved", out)
