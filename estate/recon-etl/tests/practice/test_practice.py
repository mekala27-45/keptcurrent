"""Practice checks. Each fails on main until its finding is fixed. Run: pytest -m practice"""

import os

import pytest

from recon_etl import recon
from tests.test_recon import CLAIMS, db

pytestmark = pytest.mark.practice


def test_re01_member_lookup_treats_input_as_a_value(tmp_path):
    assert recon.claims_for_member(db(tmp_path), "M100001' OR '1'='1") == []


def test_re02_publish_fails_when_the_command_fails(tmp_path):
    path = tmp_path / "m.csv"
    path.write_text("x")
    with pytest.raises(Exception):
        recon.publish(str(path), ["false"])


def test_re03_a_row_that_does_not_load_is_reported(tmp_path):
    d = db(tmp_path)
    with pytest.raises(Exception):
        recon.load(d, "stg_claim", [CLAIMS[0]])


def test_re04_report_folder_does_not_depend_on_the_working_folder():
    assert os.path.isabs(recon.REPORT_DIR)


def test_re05_unknown_table_is_refused_without_assert(tmp_path):
    d = db(tmp_path)
    with pytest.raises(ValueError):
        recon.load(d, "sqlite_master", [])


def test_re06_exit_code_is_not_zero_when_there_are_mismatches(tmp_path, monkeypatch):
    path = str(tmp_path / "recon.db")
    d = recon.connect(path)
    recon.load(d, "stg_claim", CLAIMS)
    d.close()
    monkeypatch.setattr(recon, "REPORT_DIR", str(tmp_path / "r"))
    assert recon.main([path]) != 0
