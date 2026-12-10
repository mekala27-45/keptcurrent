import pytest

from target import format_claim_ref


def test_pads_to_ten_digits():
    assert format_claim_ref(42) == "CLM-0000000042"


def test_keeps_ten_digits():
    assert format_claim_ref(1234567890) == "CLM-1234567890"


def test_refuses_zero():
    with pytest.raises(ValueError):
        format_claim_ref(0)
