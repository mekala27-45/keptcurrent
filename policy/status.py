"""Status per unit, written mitigations, and priority, from the findings snapshot.

Usage: python -m policy.status [--as-of 2026-12-10] [--out evidence/policy]

Effective status of a finding: mitigated when a valid, unexpired mitigation file covers it;
reopened when the mitigation that covered it has expired; otherwise the status the store
gave it. Status of a unit: pass, conditional while every finding that the policy does not
allow is inside its grace period, or did not pass.
"""

from __future__ import annotations

import argparse
import json
from dataclasses import asdict, dataclass, field
from datetime import date, datetime
from pathlib import Path
from typing import Any

import duckdb
import yaml

from policy import feeds

ROOT = Path(__file__).resolve().parents[1]
ACTIONS = ("by design", "by environment", "false positive", "accept the risk")
REQUIRED = (
    "id",
    "match",
    "action",
    "technique",
    "specifics",
    "remaining_risk",
    "verification",
    "approver",
    "approved",
    "expires",
)
OPEN = {"new", "open", "reopened"}


@dataclass
class Mitigation:
    id: str
    match: dict[str, Any]
    action: str
    technique: str
    specifics: str
    remaining_risk: str
    verification: str
    approver: str
    approved: date
    expires: date
    evidence: list[str] = field(default_factory=list)

    def expired(self, as_of: date) -> bool:
        return as_of > self.expires

    def covers(self, f: dict[str, Any]) -> bool:
        m = self.match
        if f["unit"] != m["unit"]:
            return False
        if "package" in m:
            if f["weakness_class"] != "vulnerable-dependency":
                return False
            if f["package"].split(":")[-1].lower() != str(m["package"]).split(":")[-1].lower():
                return False
            if "version" in m and f["version"] != str(m["version"]):
                return False
            listed = set(m.get("advisories", []))
            return bool(listed) and set(f["advisories"] or []) <= listed
        return bool(f["file"] == m["file"] and f["weakness_class"] == m["weakness_class"])


class MitigationError(ValueError):
    pass


def load_mitigation(path: Path) -> Mitigation:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    missing = [k for k in REQUIRED if not data.get(k)]
    if missing:
        raise MitigationError(f"{path.name}: missing {missing}")
    if data["action"] not in ACTIONS:
        raise MitigationError(f"{path.name}: action {data['action']!r} is not one of {ACTIONS}")
    if data["id"] != path.stem:
        raise MitigationError(f"{path.name}: id {data['id']} does not match the file name")
    approved, expires = _day(data["approved"]), _day(data["expires"])
    if expires <= approved:
        raise MitigationError(f"{path.name}: expires before it was approved")
    for ev in data.get("evidence", []):
        if not (ROOT / ev).exists():
            raise MitigationError(f"{path.name}: evidence {ev} does not exist")
    return Mitigation(
        data["id"],
        data["match"],
        data["action"],
        data["technique"],
        data["specifics"],
        data["remaining_risk"],
        data["verification"],
        data["approver"],
        approved,
        expires,
        list(data.get("evidence", [])),
    )


def _day(value: Any) -> date:
    return value if isinstance(value, date) else date.fromisoformat(str(value))


def load_mitigations(folder: Path) -> list[Mitigation]:
    return [load_mitigation(p) for p in sorted(folder.glob("*.yaml"))]


def effective_status(f: dict[str, Any], mitigations: list[Mitigation], as_of: date) -> tuple[str, str | None]:
    for m in mitigations:
        if m.covers(f):
            if m.expired(as_of):
                return ("reopened" if f["status"] in OPEN | {"mitigated"} else f["status"]), m.id
            return ("mitigated" if f["status"] in OPEN | {"mitigated"} else f["status"]), m.id
    return f["status"], None


@dataclass
class Priority:
    known_exploited: bool
    epss: float | None
    fixed_available: bool | None
    cves: list[str]
    kev_cves: list[str] = field(default_factory=list)


def grace_for(f: dict[str, Any], policy: dict[str, Any], prio: Priority | None) -> int:
    days = int(policy["grace_days"][f["severity"]])
    if prio and prio.known_exploited:
        days = min(days, int(policy["known_exploited_grace_days"]))
    return days


def age_days(f: dict[str, Any], as_of: date) -> int:
    seen = datetime.fromisoformat(str(f["first_seen"]).replace("Z", "+00:00")).date()
    return (as_of - seen).days


def unit_status(
    findings: list[dict[str, Any]], policy: dict[str, Any], prios: dict[str, Priority], as_of: date, last_scan: date
) -> dict[str, Any]:
    blocking: list[str] = []
    waiting: list[str] = []
    for f in findings:
        if f["effective"] not in OPEN:
            continue
        prio = prios.get(f["finding_id"])
        listed = bool(prio and prio.known_exploited)
        if f["severity"] not in policy["not_allowed"] and not listed:
            continue
        if age_days(f, as_of) > grace_for(f, policy, prio):
            blocking.append(f["finding_id"])
        else:
            waiting.append(f["finding_id"])
    stale = (as_of - last_scan).days > int(policy["scan_every_days"])
    status = "did not pass" if blocking or stale else ("conditional" if waiting else "pass")
    return {"status": status, "past_grace": len(blocking), "inside_grace": len(waiting), "scan_stale": stale}


def priorities(findings: list[dict[str, Any]], feeds_dir: Path) -> dict[str, Priority]:
    lock = feeds.load_lock(feeds_dir / "feeds.lock.json")
    records = json.loads(feeds.read_raw(feeds_dir, "osv-records.json.gz", lock))
    _, kev = feeds.parse_kev(json.loads(feeds.read_raw(feeds_dir, "kev.json.gz", lock)))
    epss = feeds.parse_epss_api(json.loads(feeds.read_raw(feeds_dir, "epss.json.gz", lock)))
    out: dict[str, Priority] = {}
    for f in findings:
        if f["weakness_class"] != "vulnerable-dependency":
            continue
        cves: set[str] = set()
        fixed: list[str] = []
        known_fixed = False
        for adv in f["advisories"] or []:
            if adv.startswith("CVE-"):
                cves.add(adv)
            rec = records.get(adv, {})
            cves |= {a for a in rec.get("aliases", []) if a.startswith("CVE-")}
            if "affected" in rec:
                known_fixed = True
                for affected in rec["affected"]:
                    name = affected.get("package", {}).get("name", "")
                    eco = affected.get("package", {}).get("ecosystem", "")
                    if name.split(":")[-1].lower() == f["package"].split(":")[-1].lower():
                        fixed += feeds.fixed_versions(rec, name, eco)
        scores = [epss[c][0] for c in cves if c in epss]
        out[f["finding_id"]] = Priority(
            known_exploited=any(c in kev for c in cves),
            epss=max(scores) if scores else None,
            fixed_available=bool(fixed) if known_fixed else None,
            cves=sorted(cves),
            kev_cves=sorted(c for c in cves if c in kev),
        )
    return out


def evaluate(
    snapshot: Path, mitigations: list[Mitigation], policy: dict[str, Any], as_of: date, feeds_dir: Path | None
) -> dict[str, Any]:
    con = duckdb.connect()
    cur = con.execute("SELECT * FROM read_parquet(?)", [str(snapshot)])
    cols = [d[0] for d in cur.description]
    findings = [dict(zip(cols, r, strict=True)) for r in cur.fetchall()]
    last_scan = max(datetime.fromisoformat(str(f["last_seen"]).replace("Z", "+00:00")).date() for f in findings)
    for f in findings:
        f["effective"], f["mitigation"] = effective_status(f, mitigations, as_of)
    prios = priorities(findings, feeds_dir) if feeds_dir else {}
    units: dict[str, Any] = {}
    for unit in sorted({f["unit"] for f in findings}):
        own = [f for f in findings if f["unit"] == unit]
        units[unit] = unit_status(own, policy, prios, as_of, last_scan)
        units[unit]["open"] = sum(1 for f in own if f["effective"] in OPEN)
        units[unit]["mitigated"] = sum(1 for f in own if f["effective"] == "mitigated")
        units[unit]["by_severity"] = {
            s: sum(1 for f in own if f["effective"] in OPEN and f["severity"] == s) for s in policy["grace_days"]
        }
    return {
        "as_of": as_of.isoformat(),
        "units": units,
        "mitigations": [
            {
                "id": m.id,
                "action": m.action,
                "expires": m.expires.isoformat(),
                "covers": [f["finding_id"] for f in findings if f["mitigation"] == m.id],
            }
            for m in mitigations
        ],
        "priority": {k: asdict(v) for k, v in prios.items()},
        "known_exploited_findings": sorted(k for k, v in prios.items() if v.known_exploited),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--as-of", default=date.today().isoformat())
    parser.add_argument("--snapshot", default=str(ROOT / "results" / "findings" / "findings.parquet"))
    parser.add_argument("--out", default="evidence/policy")
    args = parser.parse_args(argv)
    policy = yaml.safe_load((ROOT / "policy" / "policy.yaml").read_text(encoding="utf-8"))
    mitigations = load_mitigations(ROOT / "policy" / "mitigations")
    as_of = date.fromisoformat(args.as_of)
    result = evaluate(Path(args.snapshot), mitigations, policy, as_of, ROOT / "evidence" / "feeds")
    out = ROOT / args.out / f"status-{as_of.isoformat()}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=1, default=str) + "\n", encoding="utf-8")
    for unit, s in result["units"].items():
        line = f"{unit:16} {s['status']:13} open {s['open']:4} mitigated {s['mitigated']}"
        print(f"{line} past grace {s['past_grace']}")
    print(
        f"written {out.relative_to(ROOT)}; "
        f"{len(result['known_exploited_findings'])} findings on the known exploited list"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
