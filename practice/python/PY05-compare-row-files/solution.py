"""PY05 reference answer."""

import csv


def _rows(path, key):
    with open(path, newline="", encoding="utf-8") as handle:
        return {row[key]: row for row in csv.DictReader(handle)}


def compare_rows(left, right, key):
    l, r = _rows(left, key), _rows(right, key)
    out = []
    for k in sorted(set(l) | set(r)):
        if k not in r:
            out.append((k, "left only"))
        elif k not in l:
            out.append((k, "right only"))
        elif l[k] != r[k]:
            out.append((k, "changed"))
    return out
