"""The hand-labelled test set stays valid and keeps its quotas."""
import csv
from collections import Counter

from conftest import ROOT
from categoriser.schema import Category, Direction, TransactionLabel

ROWS = list(csv.DictReader(open(ROOT / "data/test/test.csv", encoding="utf-8")))


def test_every_row_matches_the_schema():
    for r in ROWS:
        Direction(r["direction"])
        TransactionLabel(**{k: (r[k] or None) for k in ("category", "merchant", "channel", "upi_type")})


def test_every_category_has_at_least_10_rows():
    counts = Counter(r["category"] for r in ROWS)
    assert {c.value: counts[c.value] for c in Category if counts[c.value] < 10} == {}


def test_no_duplicate_narrations():
    assert len({r["narration"] for r in ROWS}) == len(ROWS)


def test_unseen_flag_is_consistent_per_merchant():
    flags = {}
    for r in ROWS:
        if r["merchant"]:
            flags.setdefault(r["merchant"], set()).add(r["unseen_merchant"])
    assert [m for m, f in flags.items() if len(f) > 1] == []


def test_real_layout_slice_present():
    assert sum(r["bank_format"] == "federal" for r in ROWS) >= 30
