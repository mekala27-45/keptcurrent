import json

from edge_jobs import consumer, daily_totals


def test_event_is_normalised():
    raw = json.dumps({"claim_ref": "CLM-AAAA000001", "status": "paid", "amount_expr": "125.5"})
    assert consumer.handle(raw) == {"claim_ref": "CLM-AAAA000001", "status": "PAID", "amount": 125.5}


def test_totals_per_provider_per_day():
    lines = ["CLM-1,PRV0001,2026-12-01,10.00", "CLM-2,PRV0001,2026-12-01,5.50", "CLM-3,PRV0002,2026-12-01,1.00"]
    assert daily_totals.totals(lines) == {("PRV0001", "2026-12-01"): 15.5, ("PRV0002", "2026-12-01"): 1.0}
