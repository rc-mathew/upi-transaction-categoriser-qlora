"""Validate-and-retry around the local model, with the model call faked."""
from categoriser.client import categorise
from categoriser.schema import Channel

VALID = '{"category":"Food & dining","merchant":"Swiggy","channel":"UPI","upi_type":"P2M"}'


def fake(*replies):
    calls = []

    def ask(messages):
        calls.append(messages)
        return replies[len(calls) - 1]
    return ask, calls


def test_valid_output_needs_one_call():
    ask, calls = fake(VALID)
    label, raws = categorise("UPI/...", "debit", ask=ask)
    assert label.merchant == "Swiggy" and len(calls) == 1


def test_invalid_output_is_retried_with_the_error():
    ask, calls = fake(VALID.replace('"UPI"', '"INTL"'), VALID)
    label, raws = categorise("TO INTL. ECM DCC/...", "debit", ask=ask)
    assert label is not None and len(calls) == 2
    assert "not valid" in calls[1][-1]["content"]


def test_gives_up_after_retries():
    ask, _ = fake("nope", "still nope")
    label, raws = categorise("x", "debit", ask=ask)
    assert label is None and raws == ["nope", "still nope"]


def test_junk_merchant_and_stray_upi_type_are_cleaned():
    ask, _ = fake('{"category":"Food & dining","merchant":"/58","channel":"UPI","upi_type":"P2M"}')
    assert categorise("UPIOUT/.../5814", "debit", ask=ask)[0].merchant is None
    ask, _ = fake('{"category":"Loan EMI","merchant":"Bajaj Finance","channel":"NACH","upi_type":"P2M"}')
    label = categorise("ACH D- BAJAJ", "debit", ask=ask)[0]
    assert label.channel == Channel.NACH and label.upi_type is None
