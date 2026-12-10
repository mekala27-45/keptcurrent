"""PY06 reference answer."""

import sys


def main(argv):
    try:
        with open(argv[0], encoding="utf-8") as handle:
            lines = [line for line in handle if line.strip()]
    except FileNotFoundError:
        return 2
    except OSError as exc:
        print(f"cannot read {argv[0]}: {exc}", file=sys.stderr)
        return 1
    return 0 if len(lines) > 1 else 3
