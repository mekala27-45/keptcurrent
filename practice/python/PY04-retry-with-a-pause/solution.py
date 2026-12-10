"""PY04 reference answer."""

import time


def with_retry(fn, attempts=3, delay=1.0, sleep=time.sleep):
    for attempt in range(1, attempts + 1):
        try:
            return fn()
        except Exception:
            if attempt == attempts:
                raise
            sleep(delay)
