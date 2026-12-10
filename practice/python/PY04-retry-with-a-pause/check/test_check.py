"""Checker for PY04. Do not edit. Run it through practice/check.py."""

import pytest


def test_returns_once_an_attempt_succeeds(solution):
    calls = []

    def fn():
        calls.append(1)
        if len(calls) < 3:
            raise TimeoutError("busy")
        return "done"

    pauses = []
    assert solution.with_retry(fn, attempts=3, delay=0.5, sleep=pauses.append) == "done"
    assert len(calls) == 3 and pauses == [0.5, 0.5]


def test_raises_the_last_error(solution):
    calls = []

    def fn():
        calls.append(1)
        raise TimeoutError(f"busy {len(calls)}")

    with pytest.raises(TimeoutError, match="busy 2"):
        solution.with_retry(fn, attempts=2, delay=0, sleep=lambda s: None)
