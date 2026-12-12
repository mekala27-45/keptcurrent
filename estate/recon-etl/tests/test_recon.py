from recon_etl import recon

CLAIMS = [
    {"claim_ref": "CLM-AAAA000001", "member_id": "M100001", "billed": 100.0},
    {"claim_ref": "CLM-AAAA000002", "member_id": "M100002", "billed": 50.0},
]
PAYMENTS = [{"payment_id": "PAY-0000000001", "claim_ref": "CLM-AAAA000001", "paid": 100.0}]


def db(tmp_path):
    d = recon.connect(str(tmp_path / "recon.db"))
    recon.load(d, "stg_claim", CLAIMS)
    recon.load(d, "stg_payment", PAYMENTS)
    return d


def test_unpaid_claim_is_a_mismatch(tmp_path):
    assert recon.mismatches(db(tmp_path)) == [("CLM-AAAA000002", 50.0, 0)]


def test_member_lookup(tmp_path):
    assert recon.claims_for_member(db(tmp_path), "M100001") == [("CLM-AAAA000001", 100.0)]


def test_duplicate_rows_are_reported_and_not_loaded_twice(tmp_path):
    # Changed on the answers branch for RE-03: a duplicate is still not loaded twice, and is now reported.
    import pytest

    d = db(tmp_path)
    with pytest.raises(recon.LoadError) as caught:
        recon.load(d, "stg_claim", CLAIMS)
    assert len(caught.value.rows) == 2
    assert d.execute("SELECT COUNT(*) FROM stg_claim").fetchone()[0] == 2


def test_report_is_written(tmp_path, monkeypatch):
    monkeypatch.setattr(recon, "REPORT_DIR", str(tmp_path / "r"))
    path = recon.write_report([("CLM-AAAA000002", 50.0, 0)], "m.csv")
    assert open(path).read().splitlines()[1] == "CLM-AAAA000002,50.0,0"


def test_publish_runs_the_command(tmp_path):
    path = tmp_path / "m.csv"
    path.write_text("x")
    assert recon.publish(str(path), ["true"]) == str(path)
