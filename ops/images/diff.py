"""Compare two grype reports as sets of advisory ids.

Counts mislead: two scanners, or two database builds, can report the same
risk under different ids, and an end of life image can scan clean because
nobody publishes fixes for it any more. So the result is three sets of ids
(gone, new, kept), each with the packages that carried it, plus the database
build time and the distribution grype saw. Nothing here judges the move.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

SEVERITIES = ("Critical", "High", "Medium", "Low", "Negligible", "Unknown")


@dataclass
class Side:
    ref: str
    distro: str
    ids: dict[str, set[str]] = field(default_factory=dict)  # id -> packages
    severity: dict[str, str] = field(default_factory=dict)

    def as_dict(self) -> dict[str, Any]:
        return {
            "ref": self.ref,
            "distro": self.distro,
            "ids": len(self.ids),
            "by_severity": by_severity(self.severity, set(self.ids)),
        }


def read_report(doc: dict[str, Any], ref: str) -> Side:
    distro = doc.get("distro") or {}
    name = f"{distro.get('name', '')} {distro.get('version', '')}".strip() or "unknown"
    side = Side(ref=ref, distro=name)
    for match in doc.get("matches", []):
        vuln = match.get("vulnerability", {})
        vid = str(vuln.get("id", ""))
        if not vid:
            continue
        art = match.get("artifact", {})
        side.ids.setdefault(vid, set()).add(f"{art.get('name', '?')} {art.get('version', '?')}")
        side.severity[vid] = str(vuln.get("severity") or "Unknown")
    return side


def by_severity(severity: dict[str, str], ids: set[str]) -> dict[str, int]:
    out = {s: 0 for s in SEVERITIES}
    for vid in ids:
        level = severity.get(vid, "Unknown")
        out[level if level in out else "Unknown"] += 1
    return {k: v for k, v in out.items() if v}


def compare(before: Side, after: Side) -> dict[str, Any]:
    old, new = set(before.ids), set(after.ids)
    gone, added, kept = old - new, new - old, old & new
    severity = {**before.severity, **after.severity}

    def listed(ids: set[str], side: Side) -> list[dict[str, Any]]:
        return [
            {"id": vid, "severity": severity.get(vid, "Unknown"), "packages": sorted(side.ids[vid])}
            for vid in sorted(ids)
        ]

    return {
        "before": before.as_dict(),
        "after": after.as_dict(),
        "gone": {"count": len(gone), "by_severity": by_severity(severity, gone), "ids": listed(gone, before)},
        "new": {"count": len(added), "by_severity": by_severity(severity, added), "ids": listed(added, after)},
        "kept": {"count": len(kept), "by_severity": by_severity(severity, kept), "ids": listed(kept, after)},
    }


def load(path: Path, ref: str) -> Side:
    return read_report(json.loads(path.read_text(encoding="utf-8")), ref)


def summary_lines(result: dict[str, Any], label: str) -> list[str]:
    b, a = result["before"], result["after"]
    return [
        f"{label}: before {b['ref']} ({b['distro']}): {b['ids']} ids {b['by_severity']}",
        f"{label}: after {a['ref']} ({a['distro']}): {a['ids']} ids {a['by_severity']}",
        f"{label}: gone {result['gone']['count']} {result['gone']['by_severity']}",
        f"{label}: new {result['new']['count']} {result['new']['by_severity']}",
        f"{label}: kept {result['kept']['count']} {result['kept']['by_severity']}",
    ]
