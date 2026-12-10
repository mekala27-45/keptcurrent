"""PY02 reference answer."""

import json


def failed_tasks(path, day):
    with open(path, encoding="utf-8") as handle:
        rows = json.load(handle)
    return sorted(r["TaskName"] for r in rows if r["LastRunTime"][:10] == day and r["LastTaskResult"] != 0)
