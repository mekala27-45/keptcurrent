"""Practice checks. Each fails on main until its finding is fixed. Run: pytest -m practice"""

import inspect
import os
import pickle

import pytest

from audit_export import export, settings

pytestmark = pytest.mark.practice


class Marker:
    built = False

    def __reduce__(self):
        return (Marker._build, ())

    @staticmethod
    def _build():
        Marker.built = True
        return {}


def test_ae01_config_loader_builds_plain_data_only(tmp_path):
    path = tmp_path / "c.yaml"
    path.write_text("!!python/object/apply:os.getcwd []\n")
    try:
        loaded = settings.load_config(str(path))
    except Exception:
        return
    assert loaded != os.getcwd()


def test_ae02_compress_passes_the_path_as_one_argument(tmp_path):
    path = tmp_path / "claims export.csv"
    path.write_text("claim_ref\n")
    out = export.compress(str(path))
    assert os.path.exists(out) and out.endswith("claims export.csv.gz")


def test_ae03_partner_token_comes_from_the_environment(monkeypatch):
    monkeypatch.setenv("AUDIT_EXPORT_TOKEN", "set-by-ae03")
    import importlib

    importlib.reload(settings)
    assert settings.PARTNER_TOKEN == "set-by-ae03"


def test_ae04_dedupe_key_uses_a_strong_digest():
    assert len(export.dedupe_key({"a": 1})) == 64


def test_ae05_a_corrupt_cache_is_reported(tmp_path):
    path = tmp_path / "cache.bin"
    path.write_bytes(b"not a cache")
    with pytest.raises(Exception):
        export.load_cache(str(path))


def test_ae06_export_folder_does_not_depend_on_the_working_folder():
    assert os.path.isabs(settings.EXPORT_DIR)


def test_ae07_scratch_files_are_created_safely():
    assert "mktemp(" not in inspect.getsource(export.scratch_file)
    name = export.scratch_file()
    assert os.path.exists(name)
    os.remove(name)


def test_ae08_cache_does_not_run_code(tmp_path):
    path = tmp_path / "cache.bin"
    path.write_bytes(pickle.dumps(Marker()))
    Marker.built = False
    try:
        export.load_cache(str(path))
    except Exception:
        pass
    assert Marker.built is False


def test_ae09_summary_encodes_member_names():
    html = export.summary_html("P", [{"member_name": "<b>Ann</b>"}])
    assert "<b>Ann</b>" not in html and "&lt;b&gt;Ann&lt;/b&gt;" in html


def test_ae10_upload_verifies_tls_and_times_out(monkeypatch, tmp_path):
    seen = {}

    def fake_post(url, **kwargs):
        seen.update(kwargs)
        return None

    monkeypatch.setattr(export.requests, "post", fake_post)
    path = tmp_path / "a.csv"
    path.write_text("x")
    export.upload(str(path), "https://partner.keptcurrent.example/upload")
    assert seen.get("verify", True) is not False
    assert seen.get("timeout") is not None
