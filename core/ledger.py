"""evidence/ledger.yaml: one entry per capability, and the rule that a claim needs a file.

status is one of: ran, local only, not built. A capability marked ran or local only
must name an evidence file that exists. A capability marked ran on GitHub Actions
must name the workflow run. Nothing else in the repository may claim more.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

STATUSES = ("ran", "local only", "not built")


@dataclass(frozen=True)
class Entry:
    key: str
    capability: str
    status: str
    date: str | None
    where: str
    workflow_run: str | None
    evidence: str | None
    numbers: dict[str, Any] = field(default_factory=dict)
    note: str = ""
    step: int | None = None


@dataclass
class Ledger:
    entries: list[Entry]

    @classmethod
    def load(cls, path: Path) -> Ledger:
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        entries = [
            Entry(
                key=key,
                capability=item["capability"],
                status=item["status"],
                date=item.get("date"),
                where=item.get("where", ""),
                workflow_run=item.get("workflow_run"),
                evidence=item.get("evidence"),
                numbers=item.get("numbers") or {},
                note=item.get("note", ""),
                step=item.get("step"),
            )
            for key, item in (data.get("capabilities") or {}).items()
        ]
        return cls(entries)

    def get(self, key: str) -> Entry:
        for e in self.entries:
            if e.key == key:
                return e
        raise KeyError(f"ledger has no capability {key!r}")

    def problems(self, root: Path) -> list[str]:
        found: list[str] = []
        for e in self.entries:
            if e.status not in STATUSES:
                found.append(f"{e.key}: status {e.status!r} is not one of {STATUSES}")
                continue
            if e.status == "not built":
                continue
            if not e.date:
                found.append(f"{e.key}: {e.status} but no date")
            if not e.evidence:
                found.append(f"{e.key}: {e.status} but no evidence file")
            elif not (root / e.evidence).exists():
                found.append(f"{e.key}: evidence file {e.evidence} does not exist")
            if e.status == "ran" and e.where == "github actions" and not e.workflow_run:
                found.append(f"{e.key}: ran on github actions but names no workflow run")
        return found
