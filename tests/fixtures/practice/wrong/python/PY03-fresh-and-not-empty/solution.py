"""PY03: a plausible wrong answer, kept to prove the checker fails it."""

import os


def is_fresh(path, max_age_hours=24):
    return os.path.exists(path)
