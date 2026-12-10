"""Checker for PY03. Do not edit. Run it through practice/check.py."""

import os
import time


def test_fresh_file_with_content(solution, tmp_path):
    f = tmp_path / "a.csv"
    f.write_text("x")
    assert solution.is_fresh(f, 1) is True


def test_empty_file(solution, tmp_path):
    f = tmp_path / "b.csv"
    f.write_text("")
    assert solution.is_fresh(f, 1) is False


def test_old_file(solution, tmp_path):
    f = tmp_path / "c.csv"
    f.write_text("x")
    old = time.time() - 30 * 3600
    os.utime(f, (old, old))
    assert solution.is_fresh(f, 24) is False


def test_missing_file(solution, tmp_path):
    assert solution.is_fresh(tmp_path / "none.csv", 1) is False
