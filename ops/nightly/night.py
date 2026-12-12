"""Build one night's snapshot of open findings and compare it with the night before.

A snapshot holds every open finding after mitigations, with its severity, its age, its
grace period and the advisories of it that are on the known exploited list. Two snapshots
are compared per unit. A unit changed when tonight shows at least one of:

- a new finding, open tonight and absent last night;
- a finding that crossed its grace period since last night;
- a finding that is newly on the known exploited list.

A finding keeps the first_seen date it had last night, so its age survives a scan that
starts from an empty store. Nothing here opens a fix. A person starts every fix.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from datetime import date, datetime
from pathlib import Path
from typing import Any

import duckdb

from policy import status as policy_status

OPEN = policy_status.OPEN


@dataclass
class UnitChange:
    unit: str
    new: list[str] = field(default_factory=list)
    crossed_grace: list[str] = field(default_factory=list)
    newly_known_exploited: list[str] = field(default_factory=list)

    def changed(self) -> bool:
        return bool(self.new or self.crossed_grace or self.newly_known_exploited)


def read_parquet(path: Path) -> list[dict[str, Any]]:
    con = duckdb.connect()
    cur = con.execute("SELECT * FROM read_parquet(?)", [str(path)])
    cols = [d[0] for d in cur.description]
    return [dict(zip(cols, r, strict=True)) for r in cur.fetchall()]


def _day(value: Any) -> str:
    return datetime.fromisoformat(str(value).replace("Z", "+00:00")).date().isoformat()


def build(
    findings: list[dict[str, Any]],
    *,
    as_of: date,
    policy: dict[str, Any],
    mitigations: list[policy_status.Mitigation],
    prios: dict[str, policy_status.Priority],
    carry: dict[str, Any] | None,
    source: str,
    kev_catalog: str,
) -> dict[str, Any]:
    """One night's snapshot. carry is last night's snapshot, read only for first_seen."""
    before = (carry or {}).get("findings", {})
    out: dict[str, Any] = {}
    for f in findings:
        effective, mitigation = policy_status.effective_status(f, mitigations, as_of)
        if effective not in OPEN:
            continue
        fid = str(f["finding_id"])
        first_seen = min(_day(f["first_seen"]), before.get(fid, {}).get("first_seen", "9999-12-31"))
        row = {**f, "first_seen": first_seen}
        prio = prios.get(fid)
        grace = policy_status.grace_for(row, policy, prio)
        age = policy_status.age_days(row, as_of)
        held = f["severity"] in policy["not_allowed"] or bool(prio and prio.known_exploited)
        out[fid] = {
            "unit": f["unit"],
            "severity": f["severity"],
            "weakness_class": f["weakness_class"],
            "file": f["file"],
            "line": f["line"],
            "package": f["package"],
            "version": f["version"],
            "status": effective,
            "mitigation": mitigation,
            "first_seen": first_seen,
            "age_days": age,
            "grace_days": grace,
            "past_grace": bool(held and age > grace),
            "cves": prio.cves if prio else [],
            "known_exploited": prio.kev_cves if prio else [],
        }
    return {
        "as_of": as_of.isoformat(),
        "source": source,
        "kev_catalog": kev_catalog,
        "findings": dict(sorted(out.items())),
    }


def compare(last: dict[str, Any] | None, tonight: dict[str, Any]) -> list[UnitChange]:
    """Units that changed since last night, in name order. With no last night, nothing changed."""
    if last is None:
        return []
    before: dict[str, Any] = last["findings"]
    changes: dict[str, UnitChange] = {}
    for fid, f in tonight["findings"].items():
        change = changes.setdefault(f["unit"], UnitChange(f["unit"]))
        was = before.get(fid)
        if was is None:
            change.new.append(fid)
            continue
        if f["past_grace"] and not was["past_grace"]:
            change.crossed_grace.append(fid)
        if f["known_exploited"] and not was["known_exploited"]:
            change.newly_known_exploited.append(fid)
    return [c for _, c in sorted(changes.items()) if c.changed()]


def closed_since(last: dict[str, Any] | None, tonight: dict[str, Any]) -> list[str]:
    """Findings open last night that are not open tonight. Logged, never an issue."""
    if last is None:
        return []
    return sorted(set(last["findings"]) - set(tonight["findings"]))


def save(path: Path, snapshot: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(snapshot, indent=1, default=str) + "\n", encoding="utf-8")


def load(path: Path) -> dict[str, Any] | None:
    if not path.is_file():
        return None
    data: dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))
    return data


def as_dict(changes: list[UnitChange]) -> list[dict[str, Any]]:
    return [asdict(c) for c in changes]
