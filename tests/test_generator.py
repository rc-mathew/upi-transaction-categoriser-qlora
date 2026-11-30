"""The synthetic generator never leaks test-set information and emits valid labels."""
import csv
import subprocess
import sys

from conftest import ROOT
from categoriser.schema import TransactionLabel


def generate(tmp_path, n=3000, seed=7):
    out = tmp_path / f"train_{seed}.csv"
    subprocess.run([sys.executable, "scripts/generate_synthetic.py", "--n", str(n), "--out", str(out), "--seed", str(seed)],
                   cwd=ROOT, check=True, capture_output=True)
    return out


def test_no_leakage_and_valid_labels(tmp_path):
    rows = list(csv.DictReader(open(generate(tmp_path), encoding="utf-8")))
    test = list(csv.DictReader(open(ROOT / "data/test/test.csv", encoding="utf-8")))
    unseen = {r["merchant"] for r in test if r["unseen_merchant"] == "1" and r["merchant"]}
    assert {r["merchant"] for r in rows} & unseen == set()
    assert {r["narration"] for r in rows} & {r["narration"] for r in test} == set()
    for r in rows:
        TransactionLabel(**{k: (r[k] or None) for k in ("category", "merchant", "channel", "upi_type")})
        assert "," not in r["narration"]


def test_deterministic(tmp_path):
    (tmp_path / "a").mkdir()
    (tmp_path / "b").mkdir()
    assert generate(tmp_path / "a", n=500).read_text() == generate(tmp_path / "b", n=500).read_text()
