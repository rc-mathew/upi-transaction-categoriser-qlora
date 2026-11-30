"""Publish the model and the dataset to Hugging Face.

(No Space: hosting a Gradio app needs a PRO subscription, so the demo is a recording in the README.)

Run from the repo root after `hf auth login` (token type: Write) and with the GGUF at
models/upi-categoriser-q4_k_m.gguf. Safe to re-run: repos are reused and files overwritten.
"""
import os
import subprocess
import sys

from huggingface_hub import HfApi

USER = "rc-mathew"
MODEL = f"{USER}/upi-transaction-categoriser-qwen2.5-1.5b"
DATASET = f"{USER}/upi-transaction-narrations-synthetic"
GGUF = "models/upi-categoriser-q4_k_m.gguf"

api = HfApi()
print("logged in as", api.whoami()["name"])

if not os.path.exists(GGUF):
    sys.exit(f"missing {GGUF}: move the downloaded GGUF there first")
if not os.path.exists("data/synthetic/train.csv"):
    subprocess.run([sys.executable, "scripts/generate_synthetic.py"], check=True)

api.create_repo(MODEL, repo_type="model", exist_ok=True)
api.upload_file(path_or_fileobj="hf/model_card.md", path_in_repo="README.md", repo_id=MODEL)
# on the Hub the GGUF sits next to the Modelfile, not under models/
modelfile = open("Modelfile", encoding="utf-8").read().replace("./models/upi-categoriser-q4_k_m.gguf", "./upi-categoriser-q4_k_m.gguf")
api.upload_file(path_or_fileobj=modelfile.encode(), path_in_repo="Modelfile", repo_id=MODEL)
api.upload_file(path_or_fileobj=GGUF, path_in_repo="upi-categoriser-q4_k_m.gguf", repo_id=MODEL)  # ~1 GB
print("model:", f"https://huggingface.co/{MODEL}")

api.create_repo(DATASET, repo_type="dataset", exist_ok=True)
for local, remote in [("hf/dataset_card.md", "README.md"), ("data/synthetic/train.csv", "train.csv"), ("data/test/test.csv", "test.csv")]:
    api.upload_file(path_or_fileobj=local, path_in_repo=remote, repo_id=DATASET, repo_type="dataset")
print("dataset:", f"https://huggingface.co/datasets/{DATASET}")
