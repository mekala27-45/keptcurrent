"""Turn evidence files into manifest parts, one area at a time.

Usage: python scripts/collect.py <area> [<area> ...]

Each area reads only files under evidence/ (or the inventory) and writes
results/parts/<area>.json. scripts/build_manifest.py then merges the parts.
"""

from __future__ import annotations

import fnmatch
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[1]
PARTS = ROOT / "results" / "parts"
UNITS = [
    ("claims-intake", "Java 8, Spring Boot 2.5, Maven"),
    ("eligibility-api", "Java 17, Spring Boot 2.7, Maven"),
    ("remit-batch", "Java 11, Gradle"),
    ("audit-export", "Python 3.9"),
    ("recon-etl", "Python 3.9 and SQL"),
    ("edge-jobs", "PySpark and Kafka, Python 3.9"),
    ("provider-sync", "PowerShell 7"),
    ("member-portal", "React 16, Node"),
    ("rules-service", ".NET 8"),
    ("deploy", "Dockerfiles and manifests"),
]


class Part:
    def __init__(self) -> None:
        self.values: dict[str, dict[str, Any]] = {}
        self.tables: dict[str, dict[str, Any]] = {}

    def value(self, key: str, value: Any, fmt: str, source: str) -> None:
        self.values[key] = {"value": value, "format": fmt, "source": source}

    def table(self, key: str, columns: list[str], formats: list[str], rows: list[list[Any]], source: str) -> None:
        self.tables[key] = {"columns": columns, "formats": formats, "rows": rows, "source": source}

    def write(self, area: str) -> None:
        PARTS.mkdir(parents=True, exist_ok=True)
        body = {"values": self.values, "tables": self.tables}
        (PARTS / f"{area}.json").write_text(json.dumps(body, indent=2) + "\n", encoding="utf-8")


def rel(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def inventory() -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = yaml.safe_load((ROOT / "inventory" / "planted.yaml").read_text(encoding="utf-8"))[
        "items"
    ]
    return items


def estate(part: Part) -> None:
    folder = ROOT / "evidence" / "estate"
    items = inventory()
    planted = Counter(i["unit"] for i in items)
    rows: list[list[Any]] = []
    total_tests = total_checks = 0
    for unit, stack in UNITS:
        run = json.loads((folder / f"{unit}.json").read_text(encoding="utf-8"))
        prac_path = folder / f"{unit}-practice.json"
        checks = json.loads(prac_path.read_text(encoding="utf-8"))["tests"] if prac_path.exists() else 0
        if run["failures"] or run["exit_code"]:
            raise SystemExit(f"{unit}: the recorded unit run did not pass")
        rows.append([unit, stack, run["runtime"].replace('"', ""), run["tests"], checks, planted[unit]])
        total_tests += run["tests"]
        total_checks += checks
    src = rel(folder)
    part.table(
        "estate.units",
        ["Unit", "Stack", "Runtime that ran the tests", "Unit tests", "Practice checks", "Planted items"],
        ["text", "text", "text", "int", "int", "int"],
        rows,
        src,
    )
    part.value("estate.unit_tests", total_tests, "int", src)
    part.value("estate.practice_checks", total_checks, "int", src)
    inv = "inventory/planted.yaml"
    part.value("inventory.items", len(items), "int", inv)
    part.value("inventory.worked", sum(1 for i in items if i["kind"] == "worked"), "int", inv)
    part.value("inventory.practice", sum(1 for i in items if i["kind"] == "practice"), "int", inv)
    part.value("inventory.code", sum(1 for i in items if i["type"] == "code"), "int", inv)
    part.value("inventory.dependencies", sum(1 for i in items if i["type"] == "dependency"), "int", inv)
    adv = sorted((ROOT / "evidence" / "advisories").glob("osv-*.json"))[-1]
    part.value(
        "inventory.advisories_read", len(json.loads(adv.read_text(encoding="utf-8"))["confirmed"]), "int", rel(adv)
    )


def scan(part: Part) -> None:
    scans = sorted((ROOT / "evidence" / "scans").glob("*.json"))
    first, second = (json.loads(p.read_text(encoding="utf-8")) for p in scans[-2:])
    src_b = rel(scans[-1])
    versions: dict[str, tuple[str, str]] = {}
    for s in second["scanners"]:
        versions.setdefault(s["scanner"], (s["scanner_version"], s["database_time"]))
    part.table(
        "scan.scanners",
        ["Scanner", "Version", "Database or rules"],
        ["text", "text", "text"],
        [[k, v[0], v[1]] for k, v in sorted(versions.items())],
        src_b,
    )
    part.value("scan.runs_per_scan", len(second["scanners"]), "int", src_b)
    part.value("scan.observations", second["observations"], "int", src_b)
    part.value("scan.first.new", first["lifecycle"]["new"], "int", rel(scans[-2]))
    part.value("scan.second.open", second["lifecycle"]["open"], "int", src_b)
    part.value("scan.second.new", second["lifecycle"]["new"], "int", src_b)
    card_path = ROOT / "evidence" / "scorecard" / f"{second['scan_id']}.json"
    card = json.loads(card_path.read_text(encoding="utf-8"))
    src_c = rel(card_path)
    part.value("scorecard.in_scope", len(card["items_in_scope"]), "int", src_c)
    part.value("scorecard.found_any", len(card["found_by_any_scanner"]), "int", src_c)
    part.value("scorecard.missed_all", len(card["missed_by_every_scanner"]), "int", src_c)
    part.value("scorecard.missed_ids", ", ".join(card["missed_by_every_scanner"]), "text", src_c)
    rows: list[list[Any]] = []
    totals: dict[str, list[int]] = {}
    for r in card["rows"]:
        t = totals.setdefault(r["scanner"], [0, 0, 0])
        t[0] += len(r["planted"])
        t[1] += len(r["found"])
        t[2] += len(r["extra"])
    for scanner, (planted, found, extra) in sorted(totals.items()):
        rows.append([scanner, planted, found, planted - found, extra])
    part.table(
        "scorecard.by_scanner",
        ["Scanner", "Planted in scope", "Found", "Missed", "Reported but not planted"],
        ["text", "int", "int", "int", "int"],
        rows,
        src_c,
    )


def policy(part: Part) -> None:
    import duckdb

    today = ROOT / "evidence" / "policy" / "status-2026-12-10.json"
    later = ROOT / "evidence" / "policy" / "status-2027-01-10.json"
    now, then = (json.loads(p.read_text(encoding="utf-8")) for p in (today, later))
    rows = []
    for unit, s in now["units"].items():
        sev = s["by_severity"]
        rows.append(
            [
                unit,
                s["status"],
                then["units"][unit]["status"],
                s["open"],
                sev["very high"],
                sev["high"],
                sev["medium"],
                s["mitigated"],
            ]
        )
    part.table(
        "policy.units",
        [
            "Unit",
            "Status on 2026-12-10",
            "Status on 2027-01-10 if nothing changes",
            "Open",
            "Very high",
            "High",
            "Medium",
            "Mitigated",
        ],
        ["text", "text", "text", "int", "int", "int", "int", "int"],
        rows,
        rel(today),
    )
    part.value("policy.as_of", now["as_of"], "text", rel(today))
    kev = now["known_exploited_findings"]
    part.value("priority.known_exploited", len(kev), "int", rel(today))
    prio = now["priority"]
    part.value("priority.dependency_findings", len(prio), "int", rel(today))
    part.value("priority.fixed_available", sum(1 for v in prio.values() if v["fixed_available"]), "int", rel(today))
    con = duckdb.connect()
    snap = str(ROOT / "results" / "findings" / "findings.parquet")
    kev_rows = []
    for fid in kev:
        row = con.execute(
            "SELECT unit, package, version FROM read_parquet(?) WHERE finding_id = ?", [snap, fid]
        ).fetchone()
        if row is None:
            raise SystemExit(f"finding {fid} is not in the snapshot")
        unit, pkg, ver = row
        listed = ", ".join(prio[fid]["kev_cves"])
        others = len(prio[fid]["cves"]) - len(prio[fid]["kev_cves"])
        epss = prio[fid]["epss"]
        kev_rows.append([unit, pkg, ver, listed, others, epss if epss is not None else 0.0])
    part.table(
        "priority.kev",
        ["Unit", "Package", "Version", "On the known exploited list", "Other CVEs", "Highest exploit prediction score"],
        ["text", "text", "text", "text", "int", "float2"],
        sorted(kev_rows),
        rel(today),
    )
    mit_rows = []
    for m in now["mitigations"]:
        data = yaml.safe_load((ROOT / "policy" / "mitigations" / f"{m['id']}.yaml").read_text(encoding="utf-8"))
        target = data["match"].get("package") or data["match"].get("file", "").split("/")[-1]
        mit_rows.append([m["id"], data["match"]["unit"], target, m["action"], m["expires"], len(m["covers"])])
    part.table(
        "policy.mitigations",
        ["Mitigation", "Unit", "Covers", "Action", "Expires", "Findings covered today"],
        ["text", "text", "text", "text", "text", "int"],
        mit_rows,
        rel(today),
    )
    lock = ROOT / "evidence" / "feeds" / "feeds.lock.json"
    entries = json.loads(lock.read_text(encoding="utf-8"))["entries"]
    part.table(
        "priority.feeds",
        ["Feed file", "Source", "Rows", "Fetched", "SHA-256"],
        ["text", "text", "int", "text", "text"],
        [[e["name"], e["url"], e["rows"], e["fetched_at"], e["sha256"][:16]] for e in entries],
        rel(lock),
    )


def sql(part: Part) -> None:
    sources = [("session container", ROOT / "evidence" / "sql" / "tunings.json")]
    for label, folder in (("Linux runner container", "linux"), ("Windows runner LocalDB", "windows")):
        found = sorted((ROOT / "evidence" / "ci").glob(f"sql-*/sql-{folder}/tunings.json"))
        if found:
            sources.append((label, found[-1]))
    rows: list[list[Any]] = []
    for label, path in sources:
        data = json.loads(path.read_text(encoding="utf-8"))
        for r in data["tunings"]:
            b, a = r["before"], r["after"]
            rows.append(
                [
                    r["id"],
                    r["pattern"],
                    label,
                    b["reads"],
                    a["reads"],
                    r["cut"],
                    b["elapsed_ms"],
                    a["elapsed_ms"],
                    "yes" if r["kept_result"] else "no",
                    ", ".join(b["operators"]) + " to " + ", ".join(a["operators"]),
                ]
            )
        if label == "session container":
            server = data["server"]
            part.value("sql.server", server["version"], "text", rel(path))
            part.value("sql.claims", server["claims"], "int", rel(path))
            part.value("sql.payments", server["payments"], "int", rel(path))
            part.value("sql.worked", len(data["tunings"]), "int", rel(path))
    part.table(
        "sql.tunings",
        [
            "Piece",
            "Pattern",
            "Where",
            "Reads before",
            "Reads after",
            "Cut",
            "Elapsed ms before",
            "Elapsed ms after",
            "Same result",
            "Plan",
        ],
        ["text", "text", "text", "int", "int", "pct1", "float1", "float1", "text", "text"],
        rows,
        rel(sources[0][1]),
    )


def fixes(part: Part) -> None:
    prs = json.loads((ROOT / "evidence" / "fixes" / "pull-requests.json").read_text(encoding="utf-8"))
    spec = yaml.safe_load((ROOT / "fixes" / "fixes.yaml").read_text(encoding="utf-8"))["fixes"]
    rows: list[list[Any]] = []
    verified = 0
    for f in spec:
        ev_path = ROOT / "evidence" / "fixes" / f"{f['id']}.json"
        ev = json.loads(ev_path.read_text(encoding="utf-8"))
        verified += 1 if ev["verified"] else 0
        case = f["case"] if f["type"] == "dependency" else "code"
        rows.append(
            [
                f["id"],
                ", ".join(f["items"]),
                case,
                "yes" if ev["test_failed_before"] else "no",
                "yes" if ev["test_passed_after"] else "no",
                ev["unit_suite_after"]["tests"],
                "yes" if ev["rescan"]["clean"] else "no",
                f"#{prs[f['id']]['number']}",
            ]
        )
    src = "evidence/fixes"
    part.value("fixes.count", len(spec), "int", src)
    part.value("fixes.verified", verified, "int", src)
    part.table(
        "fixes.table",
        [
            "Fix",
            "Items",
            "Case",
            "Test fails before",
            "Passes after",
            "Unit tests after",
            "Rescan clean",
            "Pull request",
        ],
        ["text", "text", "text", "text", "text", "int", "text", "text"],
        rows,
        src,
    )


def tasks(part: Part) -> None:
    found = sorted((ROOT / "evidence" / "ci").glob("tasks-*/task-lab/task-report.json"))
    if not found:
        return
    path = found[-1]
    report = json.loads(path.read_text(encoding="utf-8"))
    rows: list[list[Any]] = []
    matched = planted = caught = 0
    for r in report:
        expected = r["Expected"]
        like = expected["CauseLike"].lower()
        ok = r["Status"] == expected["Status"] and (not like or fnmatch.fnmatch(r["Cause"].lower(), like))
        matched += ok
        if expected["Status"] != "healthy":
            planted += 1
            caught += ok
        rows.append([r["Name"], expected["Status"], r["Status"], r["Cause"] or "none", "yes" if ok else "no"])
    src = rel(path)
    part.value("tasks.total", len(report), "int", src)
    part.value("tasks.matched", matched, "int", src)
    part.value("tasks.planted", planted, "int", src)
    part.value("tasks.caught", caught, "int", src)
    part.table(
        "tasks.table",
        ["Task", "Planned", "Monitor said", "Cause it named", "Match"],
        ["text", "text", "text", "text", "text"],
        rows,
        src,
    )


def practice(part: Part) -> None:
    """Checker proofs: the latest local file per kind, and the latest CI files if fetched."""
    sources: list[tuple[str, Path]] = []
    for kind in ("drills", "java", "units", "deps", "images"):
        local = sorted((ROOT / "evidence" / "practice").glob(f"{kind}-*.json"))
        if local:
            sources.append(("session", local[-1]))
    for name, label in (
        ("drills-windows.json", "Windows runner"),
        ("java-linux.json", "Linux runner"),
        ("units-linux.json", "Linux runner"),
        ("deps-linux.json", "Linux runner"),
        ("images-linux.json", "Linux runner"),
    ):
        found = sorted((ROOT / "evidence" / "ci").glob(f"practice-*/*/{name}"))
        if found:
            sources.append((label, found[-1]))
    if not sources:
        return
    rows: list[list[Any]] = []
    for label, path in sources:
        data = json.loads(path.read_text(encoding="utf-8"))
        groups: dict[str, list[dict[str, Any]]] = {}
        for item in data["items"]:
            groups.setdefault(item["group"], []).append(item)
        for group, items in groups.items():
            seen = [i for i in items if i.get("found_on_main_scan") and i.get("rescan_clean") is not None]
            gone = [i for i in seen if i["rescan_clean"]]
            aged = [i for i in items if i.get("main") and i.get("answer")]
            if aged:
                moved = [i for i in aged if i["main"]["verdict"] == "ended" and i["answer"]["verdict"] == "supported"]
                check = f"{len(moved)} of {len(aged)} ended on main, supported after"
            elif seen:
                check = f"{len(gone)} of {len(seen)} found on main, gone after"
            else:
                check = "not part of this check"
            rows.append(
                [
                    group,
                    label,
                    sum(1 for i in items if i["ok"] is not None),
                    sum(1 for i in items if i["ok"] is True),
                    check,
                    data["answers_commit"][:7],
                ]
            )
            if label == "session":
                part.value(f"practice.{group}.items", sum(1 for i in items if i["ok"] is not None), "int", rel(path))
                part.value(f"practice.{group}.ok", sum(1 for i in items if i["ok"] is True), "int", rel(path))
    part.table(
        "practice.table",
        ["Group", "Where", "Checkers", "Proven", "Check of the answers", "Answers commit"],
        ["text", "text", "int", "int", "text", "text"],
        rows,
        "evidence/practice",
    )


AREAS = {
    "estate": estate,
    "scan": scan,
    "policy": policy,
    "sql": sql,
    "fixes": fixes,
    "tasks": tasks,
    "practice": practice,
}


def main(argv: list[str]) -> int:
    for area in argv or list(AREAS):
        part = Part()
        AREAS[area](part)
        part.write(area)
        print(f"part written: results/parts/{area}.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
