"""Checker for PY02. Do not edit. Run it through practice/check.py."""


def test_lists_the_failures_of_the_day(solution, data):
    assert solution.failed_tasks(data / "task-info.json", "2026-12-09") == ["KC-Load", "KC-Sync"]


def test_other_days_do_not_count(solution, data):
    assert solution.failed_tasks(data / "task-info.json", "2026-12-08") == ["KC-Report"]
