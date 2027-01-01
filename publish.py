"""Uploads the three Hugging Face repositories and tags them. usage: publish.py runs/20 v1.0"""
import sys

from huggingface_hub import HfApi

run, tag = sys.argv[1:]
api, me = HfApi(), "Lucasgitguy-co/"
jobs = [
    ("stupid-llm-data", "dataset", "data", ["*.jsonl"], "cards/data.md"),
    ("stupid-llm", "model", run, ["*.json", "*.safetensors", "merges.txt"], "cards/model.md"),
    ("stupid-llm-GGUF", "model", "models/gguf", ["stupid-llm-*.gguf"], "cards/gguf.md"),
]
for name, kind, folder, files, card in jobs:
    api.create_repo(me + name, repo_type=kind, private=False, exist_ok=True)
    extra = {"path_in_repo": "data"} if kind == "dataset" else {}
    api.upload_folder(repo_id=me + name, repo_type=kind, folder_path=folder, allow_patterns=files, ignore_patterns=["._*", "**/._*"], commit_message=f"stupid-llm {tag}", **extra)
    for local, remote in ((card, "README.md"), ("NOTICE", "NOTICE")):
        api.upload_file(repo_id=me + name, repo_type=kind, path_or_fileobj=local, path_in_repo=remote, commit_message=f"{remote} for {tag}")
    api.create_tag(me + name, repo_type=kind, tag=tag, exist_ok=True)
    print(me + name, sorted(x for x in api.list_repo_files(me + name, repo_type=kind)))
