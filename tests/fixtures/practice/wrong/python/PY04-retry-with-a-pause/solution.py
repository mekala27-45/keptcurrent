"""PY04: a plausible wrong answer, kept to prove the checker fails it."""

import time


def with_retry(fn, attempts=3, delay=1.0, sleep=time.sleep):
    try:
        return fn()
    except Exception:
        return fn()
