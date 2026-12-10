"""PY05: a plausible wrong answer, kept to prove the checker fails it."""

import csv


def compare_rows(left, right, key):
    a = {r[key] for r in csv.DictReader(open(left))}
    b = {r[key] for r in csv.DictReader(open(right))}
    return sorted((k, "changed") for k in a ^ b)
