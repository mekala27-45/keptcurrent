"""Checker for PY09. Do not edit. Run it through practice/check.py."""

import os
import time


def test_newest_match(solution, tmp_path):
    for name in ("a.csv", "b.csv", "c.txt"):
        (tmp_path / name).write_text("x")
    now = time.time()
    os.utime(tmp_path / "a.csv", (now - 3600, now - 3600))
    os.utime(tmp_path / "c.txt", (now + 3600, now + 3600))
    (tmp_path / "z.csv").mkdir()
    assert solution.newest_file(tmp_path, "*.csv").name == "b.csv"


def test_none_when_nothing_matches(solution, tmp_path):
    assert solution.newest_file(tmp_path, "*.none") is None
