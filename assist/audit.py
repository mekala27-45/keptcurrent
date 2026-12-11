"""An append only audit log with a hash chain and an optional checkpoint.

Each line carries the hash of the line before it. That shows an edit to any line that has a line after it,
and a line deleted from the middle. A chain alone cannot show a change to the last line, or lines cut from
the end: the shorter log is still a whole chain. For that, take a checkpoint (the line count and the hash
of the last line) and keep it where the writer of the log cannot change it, for example committed to the
repository or in a CI job summary. verify() with that checkpoint then shows an edited or missing tail.
"""

from __future__ import annotations

import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

GENESIS = "0" * 64


def _lines(log: Path) -> list[str]:
    return log.read_text(encoding="utf-8").splitlines() if log.exists() else []


def _hash(line: str) -> str:
    return hashlib.sha256(line.encode()).hexdigest()


def record(log: Path, event: str, actor: str, **fields: Any) -> dict[str, Any]:
    lines = _lines(log)
    prev = _hash(lines[-1]) if lines else GENESIS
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


def checkpoint(log: Path) -> dict[str, Any]:
    """The line count and the hash of the last line. Store it away from the log."""
    lines = _lines(log)
    return {"seq": len(lines), "sha256": _hash(lines[-1]) if lines else GENESIS}


def verify(log: Path, trusted: dict[str, Any] | None = None) -> list[str]:
    """Problems with the chain, empty when it is whole.

    Without a trusted checkpoint, a changed last line or lines cut from the end are not detected.
    """
    problems = []
    prev = GENESIS
    lines = _lines(log)
    for number, line in enumerate(lines, start=1):
        entry = json.loads(line)
        if entry.get("seq") != number:
            problems.append(f"line {number}: sequence {entry.get('seq')}")
        if entry.get("prev") != prev:
            problems.append(f"line {number}: does not follow line {number - 1}")
        prev = _hash(line)
    if trusted is not None:
        seq = int(trusted["seq"])
        if len(lines) < seq:
            problems.append(f"log has {len(lines)} lines, the checkpoint was taken at {seq}")
        elif seq and _hash(lines[seq - 1]) != trusted["sha256"]:
            problems.append(f"line {seq}: does not match the checkpoint")
    return problems
