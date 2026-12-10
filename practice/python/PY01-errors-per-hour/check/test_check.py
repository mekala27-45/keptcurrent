"""Checker for PY01. Do not edit. Run it through practice/check.py."""


def test_counts_errors_per_hour(solution, data):
    assert solution.errors_per_hour(data / "jobs.log") == [
        ("2026-12-09 01:00", 2),
        ("2026-12-09 02:00", 1),
        ("2026-12-09 03:00", 3),
    ]


def test_no_errors_gives_an_empty_list(solution, tmp_path):
    f = tmp_path / "clean.log"
    f.write_text("2026-12-09T01:00:00 INFO job=x ok\n")
    assert solution.errors_per_hour(f) == []
