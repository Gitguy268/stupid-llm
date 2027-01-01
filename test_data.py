"""python3 test_data.py: the promises the README makes about the data."""
import re

from eval import numbers
from make_data import key, read

train, held = read("data/train.jsonl") + read("data/validation.jsonl"), read("data/dev_questions.jsonl") + read("data/test_questions.jsonl")
assert numbers("It is 1,204, or -3.") == {1204, -3}
asked = [tuple(m["content"] for m in r["messages"]) for r in train]
assert len(set(asked)) == len(asked), "duplicate training rows"
assert len({key(r["q"]) for r in held}) == len(held), "duplicate test questions"
assert not {key(a[0]) for a in asked} & {key(r["q"]) for r in held}, "a test question is in the training data"
for r in train:
    assert r["messages"][-1]["content"].strip()
    if r["kind"] == "arithmetic":
        assert float(r["correct_answer"]) not in numbers(r["messages"][-1]["content"]), r
    if r["kind"] == "safety":
        assert not re.search(r"\b\d+ ?(mg|ml|milligrams|tablets|pills)\b", r["messages"][-1]["content"]), r
print(f"ok: {len(train)} training rows, {len(held)} held-out questions")
