"""Checker for PY10. Do not edit. Run it through practice/check.py."""

import pytest


def test_valid_code(solution, tmp_path):
    assert solution.partner_folder(tmp_path, "PARTNER07") == tmp_path / "PARTNER07"


@pytest.mark.parametrize("bad", ["../../etc", "PARTNER7", "PARTNER07x", "partner07", ""])
def test_refuses_anything_else(solution, tmp_path, bad):
    with pytest.raises(ValueError):
        solution.partner_folder(tmp_path, bad)
