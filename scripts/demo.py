"""Categorise a few statement lines with the local Ollama model and show the time per line.

Usage (repo root, after `ollama create upi-categoriser -f Modelfile`):
    python scripts/demo.py                       # built-in examples
    python scripts/demo.py "UPI/.../5814" debit  # your own line
"""
import json
import sys
import time
import urllib.request

sys.path.insert(0, "src")
from categoriser.prompt import chat  # noqa: E402

EXAMPLES = [
    ("UPIOUT/618204417735/q512093847@ybl/Paid via /5814", "debit"),
    ("UPI-SWIGGY-swiggy.upi@axisbank-UTIB0000100-433812094512-PAYMENT FROM PHONE", "debit"),
    ("ACH D- BAJAJ FINANCE LTD-CITI00000000412345", "debit"),
    ("ACH RTN CHRGS 251126 BAJAJ FINANCE", "debit"),
    ("NEFT CR-CITI0000002-ACME ANALYTICS PVT LTD-SALARY NOV 2026-CITIN26330198765", "credit"),
]


def ask(narration, direction):
    body = json.dumps({"model": "upi-categoriser", "stream": False, "options": {"temperature": 0},
                       "messages": chat({"narration": narration, "direction": direction}, with_answer=False)}).encode()
    req = urllib.request.Request("http://localhost:11434/api/chat", data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read())["message"]["content"].strip()


lines = [(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "debit")] if len(sys.argv) > 1 else EXAMPLES
ask(*lines[0])  # load the model before timing
print("Fine-tuned Qwen2.5 1.5B, 4-bit, laptop CPU, no data leaves this machine\n")
for narration, direction in lines:
    t0 = time.perf_counter()
    out = ask(narration, direction)
    print(f"{narration}  ({direction})\n  -> {out}   [{(time.perf_counter() - t0):.1f} s]\n")
