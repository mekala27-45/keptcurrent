"""PY05 reference answer."""

import csv


def _rows(path, key):
    with open(path, newline="", encoding="utf-8") as handle:
        return {row[key]: row for row in csv.DictReader(handle)}


def compare_rows(left, right, key):
    lrows, rrows = _rows(left, key), _rows(right, key)
    out = []
    for k in sorted(set(lrows) | set(rrows)):
        if k not in rrows:
            out.append((k, "left only"))
        elif k not in lrows:
            out.append((k, "right only"))
        elif lrows[k] != rrows[k]:
            out.append((k, "changed"))
    return out
