"""Predict the test set with the fine-tuned model served locally by Ollama (laptop CPU).

Writes a predictions CSV for categoriser.evaluate and prints CPU latency.
Usage (repo root, after `ollama create upi-categoriser -f Modelfile`):
    python scripts/ollama_predict.py data/test/test.csv runs/qwen_ollama.csv
"""
import csv
import json
import statistics
import sys
import time
import urllib.request

sys.path.insert(0, "src")
from categoriser.prompt import chat  # noqa: E402

URL = "http://localhost:11434/api/chat"
MODEL = "upi-categoriser"


def ask(messages):
    body = json.dumps({"model": MODEL, "messages": messages, "stream": False,
                       "options": {"temperature": 0, "num_predict": 64}}).encode()
    req = urllib.request.Request(URL, data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read())["message"]["content"].strip()


test_path, out_path = sys.argv[1], sys.argv[2]
rows = list(csv.DictReader(open(test_path, encoding="utf-8")))
ask(chat(rows[0], with_answer=False))  # warm-up: the first call loads the model into RAM

out, times = [], []
for i, r in enumerate(rows, 1):
    t0 = time.perf_counter()
    text = ask(chat(r, with_answer=False))
    times.append((time.perf_counter() - t0) * 1000)
    out.append([r["narration"], text, round(times[-1])])
    if i % 25 == 0:
        print(f"{i}/{len(rows)}")

with open(out_path, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["narration", "output", "latency_ms"])
    w.writerows(out)
times.sort()
print(f"wrote {out_path}")
print(f"CPU latency per transaction: median {statistics.median(times):.0f} ms, p95 {times[int(len(times) * 0.95)]:.0f} ms")
print(f"1,000 transactions: about {statistics.mean(times) * 1000 / 60000:.1f} min, cost Rs 0")
