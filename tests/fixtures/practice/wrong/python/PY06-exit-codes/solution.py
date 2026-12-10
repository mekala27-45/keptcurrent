"""PY06: a plausible wrong answer, kept to prove the checker fails it."""

import os


def main(argv):
    return 0 if os.path.exists(argv[0]) else 2
