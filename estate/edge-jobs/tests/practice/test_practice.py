"""Practice checks. Each fails on main until its finding is fixed. Run: pytest -m practice"""

import json

import pytest

from edge_jobs import consumer

pytestmark = pytest.mark.practice


def test_ej01_amount_is_parsed_not_evaluated():
    raw = json.dumps({"claim_ref": "C1", "status": "paid", "amount_expr": "len('abc')"})
    try:
        result = consumer.handle(raw)
    except (ValueError, TypeError):
        return
    assert result["amount"] != 3.0


def test_ej02_sasl_password_comes_from_the_environment(monkeypatch):
    monkeypatch.setenv("EDGE_SASL_PASSWORD", "set-by-ej02")
    import importlib

    importlib.reload(consumer)
    assert consumer.SASL_PASSWORD == "set-by-ej02"
