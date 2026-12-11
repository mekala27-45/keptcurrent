"""An append only audit log. Each line carries the hash of the line before it, so an edit or a deleted line shows."""

from __future__ import annotations

import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

GENESIS = "0" * 64


def _lines(log: Path) -> list[str]:
    return log.read_text(encoding="utf-8").splitlines() if log.exists() else []


def record(log: Path, event: str, actor: str, **fields: Any) -> dict[str, Any]:
    lines = _lines(log)
    prev = hashlib.sha256(lines[-1].encode()).hexdigest() if lines else GENESIS
    entry = {
        "seq": len(lines) + 1,
        "at": datetime.now(UTC).isoformat(timespec="seconds"),
        "event": event,
        "actor": actor,
        **fields,
        "prev": prev,
    }
    log.parent.mkdir(parents=True, exist_ok=True)
    with log.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, sort_keys=True) + "\n")
    return entry


def read(log: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in _lines(log)]


def verify(log: Path) -> list[str]:
    """Problems with the chain, empty when it is whole."""
    problems = []
    prev = GENESIS
    for number, line in enumerate(_lines(log), start=1):
        entry = json.loads(line)
        if entry.get("seq") != number:
            problems.append(f"line {number}: sequence {entry.get('seq')}")
        if entry.get("prev") != prev:
            problems.append(f"line {number}: does not follow line {number - 1}")
        prev = hashlib.sha256(line.encode()).hexdigest()
    return problems
