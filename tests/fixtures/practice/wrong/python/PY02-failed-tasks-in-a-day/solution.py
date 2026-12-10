"""PY02: a plausible wrong answer, kept to prove the checker fails it."""

import json


def failed_tasks(path, day):
    return [r["TaskName"] for r in json.load(open(path)) if r["LastTaskResult"] == 1]
