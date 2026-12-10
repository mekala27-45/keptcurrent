"""PY01 reference answer."""

from collections import Counter
from datetime import datetime


def errors_per_hour(path):
    counts = Counter()
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            stamp, level = line.split(" ", 2)[:2]
            if level == "ERROR":
                counts[datetime.fromisoformat(stamp).strftime("%Y-%m-%d %H:00")] += 1
    return sorted(counts.items())
