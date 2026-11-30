"""Scoring maths on small hand-checked cases."""
from categoriser.evaluate import _selfcheck, loose, parse, score

GOOD = '{"category":"Food & dining","merchant":"Swiggy","channel":"UPI","upi_type":"P2M"}'


def test_selfcheck():
    _selfcheck()


def test_parse_rejects_out_of_schema_values():
    assert parse(GOOD) is not None
    assert parse(GOOD.replace('"UPI"', '"INTL"')) is None
    assert parse(GOOD.replace("}", ',"recurring":false}')) is None  # extra fields are forbidden
    assert parse("not json") is None


def test_lenient_merchant_match():
    assert loose("Spencer's", "Spencers Retail")
    assert loose("Instamart", "Swiggy Instamart")
    assert loose(None, "")
    assert not loose("Amazon", None)
    assert not loose("Zomato", "Swiggy")


def test_perfect_predictions_score_one():
    rows = [{"category": "Food & dining", "merchant": "Swiggy", "unseen_merchant": "0", "bank_format": "federal"}] * 4
    r = score(rows, [GOOD] * 4)
    assert r["macro_f1"] == 1.0 and r["json_validity"] == 1.0 and r["real_layout_accuracy"] == 1.0
