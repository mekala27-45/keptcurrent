from target import format_claim_ref


def test_starts_with_clm():
    assert format_claim_ref(42).startswith("CLM-")
