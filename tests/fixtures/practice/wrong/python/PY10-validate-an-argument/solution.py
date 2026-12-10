"""PY10: a plausible wrong answer, kept to prove the checker fails it."""

from pathlib import Path


def partner_folder(root, partner):
    if not partner:
        raise ValueError("empty")
    return Path(root) / partner
