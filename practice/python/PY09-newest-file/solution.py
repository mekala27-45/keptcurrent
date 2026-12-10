"""PY09 reference answer."""

from pathlib import Path


def newest_file(folder, pattern="*"):
    files = [p for p in Path(folder).glob(pattern) if p.is_file()]
    return max(files, key=lambda p: p.stat().st_mtime) if files else None
