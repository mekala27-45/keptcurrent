import csv
import gzip
import os

from ecdsa import NIST256p, SigningKey

from audit_export import export, settings

ROWS = [
    {"claim_ref": "CLM-AAAA000001", "member_id": "M100001", "member_name": "Pat Example", "provider_id": "PRV0001", "amount": "10.00", "status": "PAID"},
    {"claim_ref": "CLM-AAAA000001", "member_id": "M100001", "member_name": "Pat Example", "provider_id": "PRV0001", "amount": "10.00", "status": "PAID"},
    {"claim_ref": "CLM-AAAA000002", "member_id": "M100002", "member_name": "Sam Example", "provider_id": "PRV0002", "amount": "20.00", "status": "DENIED"},
]
COLUMNS = ["claim_ref", "member_id", "provider_id", "amount", "status"]


def test_config_reads_columns(tmp_path):
    cfg = settings.load_config(os.path.join(os.path.dirname(__file__), "..", "config", "export.yaml"))
    assert cfg["columns"][0] == "claim_ref"


def test_csv_drops_duplicate_rows(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "EXPORT_DIR", str(tmp_path))
    path = export.write_csv(ROWS, COLUMNS, "claims.csv")
    with open(path) as handle:
        assert len(list(csv.DictReader(handle))) == 2


def test_signature_verifies(tmp_path):
    path = tmp_path / "a.csv"
    path.write_text("x")
    key, signature = export.sign(str(path), SigningKey.generate(curve=NIST256p))
    assert key.get_verifying_key().verify(signature, b"x")


def test_compress_writes_gzip(tmp_path):
    path = tmp_path / "a.csv"
    path.write_text("claim_ref\n")
    with gzip.open(export.compress(str(path)), "rt") as handle:
        assert handle.read() == "claim_ref\n"


def test_scratch_file_exists():
    name = export.scratch_file()
    assert os.path.exists(name)
    os.remove(name)


def test_missing_cache_is_empty(tmp_path):
    assert export.load_cache(str(tmp_path / "none.bin")) == {}


def test_summary_lists_members():
    assert "Pat Example" in export.summary_html("PARTNER01", ROWS)


def test_compress_passes_the_path_as_one_argument(tmp_path):
    path = tmp_path / "claims export.csv"
    path.write_text("claim_ref\n")
    out = export.compress(str(path))
    assert os.path.exists(out) and out.endswith("claims export.csv.gz")


def installed(name):
    from importlib.metadata import version

    return tuple(int(part) for part in version(name).split(".")[:3])


def test_requests_is_at_or_past_its_fixed_versions():
    # OSV lists GHSA-j8r2-6x86-q33q as fixed in 2.31.0 and GHSA-9wx4-h78v-vm56 as fixed in 2.32.0.
    assert installed("requests") >= (2, 32, 0)


def installed(name):
    from importlib.metadata import version

    return tuple(int(part) for part in version(name).split(".")[:3])


def test_ecdsa_is_at_or_past_the_fix_for_the_der_length_advisory():
    # OSV lists GHSA-9f5j-8jwj-x28g as fixed in 0.19.2. GHSA-wj6h-64fc-37mp has no fix: see MIT-002.
    assert installed("ecdsa") >= (0, 19, 2)
