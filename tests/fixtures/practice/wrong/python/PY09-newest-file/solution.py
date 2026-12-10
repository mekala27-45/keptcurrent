"""PY09: a plausible wrong answer, kept to prove the checker fails it."""

from pathlib import Path


def newest_file(folder, pattern="*"):
    files = sorted(Path(folder).glob(pattern))
    return files[-1] if files else None
