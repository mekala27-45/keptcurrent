"""PY08 reference answer."""

import csv
from collections import defaultdict
from decimal import Decimal


def paid_by_provider(path):
    totals = defaultdict(Decimal)
    with open(path, newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            totals[row["provider_id"]] += Decimal(row["amount"])
    return sorted(totals.items())
