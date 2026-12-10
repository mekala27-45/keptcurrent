"""Checker for PY08. Do not edit. Run it through practice/check.py."""

from decimal import Decimal


def test_sums_per_provider(solution, data):
    assert solution.paid_by_provider(data / "claims.csv") == [
        ("PRV0001", Decimal("10.75")),
        ("PRV0002", Decimal("10.00")),
        ("PRV0003", Decimal("100.00")),
        ("PRV0004", Decimal("0.30")),
    ]


def test_totals_are_exact_decimals(solution, data):
    assert all(isinstance(total, Decimal) for _, total in solution.paid_by_provider(data / "claims.csv"))
