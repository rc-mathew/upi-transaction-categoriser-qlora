"""Predict the test set with the fine-tuned model served locally by Ollama (laptop CPU).

Every output is validated against the schema, retried once if invalid, and cleaned
(categoriser.client). Writes a predictions CSV for categoriser.evaluate and prints CPU latency.
Usage (repo root, after `ollama create upi-categoriser -f Modelfile`):
    python scripts/ollama_predict.py data/test/test.csv runs/qwen_ollama.csv
    python scripts/ollama_predict.py data/test/test.csv runs/qwen_ollama_raw.csv --raw   # no validation, as before
"""
import argparse
import csv
import statistics
import sys
import time

sys.path.insert(0, "src")
from categoriser.client import ask, categorise  # noqa: E402
from categoriser.prompt import chat  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("test_csv")
ap.add_argument("out_csv")
ap.add_argument("--raw", action="store_true", help="skip validation and retry")
args = ap.parse_args()

rows = list(csv.DictReader(open(args.test_csv, encoding="utf-8")))
ask(chat(rows[0], with_answer=False))  # warm-up: the first call loads the model into RAM

out, times, retried = [], [], 0
for i, r in enumerate(rows, 1):
    t0 = time.perf_counter()
    if args.raw:
        raw = ask(chat(r, with_answer=False))
        output, raws = raw, [raw]
    else:
        label, raws = categorise(r["narration"], r["direction"])
        output = label.model_dump_json() if label else raws[-1]
        retried += len(raws) > 1
    times.append((time.perf_counter() - t0) * 1000)
    out.append([r["narration"], output, raws[0], round(times[-1])])
    if i % 25 == 0:
        print(f"{i}/{len(rows)}")

with open(args.out_csv, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["narration", "output", "first_raw_output", "latency_ms"])
    w.writerows(out)
times.sort()
print(f"wrote {args.out_csv}; retried {retried} of {len(rows)}")
print(f"CPU latency per transaction: median {statistics.median(times):.0f} ms, p95 {times[int(len(times) * 0.95)]:.0f} ms")
print(f"1,000 transactions: about {statistics.mean(times) * 1000 / 60000:.1f} min, cost Rs 0")
