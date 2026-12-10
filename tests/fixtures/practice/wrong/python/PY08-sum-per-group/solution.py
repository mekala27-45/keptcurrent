"""PY08: a plausible wrong answer, kept to prove the checker fails it."""

import csv


def paid_by_provider(path):
    totals = {}
    for row in csv.DictReader(open(path)):
        totals[row["provider_id"]] = totals.get(row["provider_id"], 0) + float(row["amount"])
    return sorted(totals.items())
