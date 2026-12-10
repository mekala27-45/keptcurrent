"""The findings store: SARIF in, one table of findings out, with a lifecycle per finding.

Observations are what each scanner said in one scan. Findings merge the observations
that describe the same thing: the same code in the same file with the same weakness
class, or the same package and version in the same unit. A finding keeps its id across
scans while the code around it stays the same, even when its lines move.

Status follows: new, open, fixed, reopened, mitigated. Fixed is set only by a rescan
that no longer reports the finding; closing a worked fix also needs its passing test,
which the policy checks (policy/status.py).
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import duckdb

from scan import deppath
from scan.fingerprint import window
from scan.model import SEVERITIES, Finding, ScanRecord

ROOT = Path(__file__).resolve().parents[1]
PRIORITY = ["spotbugs", "semgrep", "bandit", "psscriptanalyzer", "gitleaks", "osv-scanner", "grype"]
LINE_SLACK = 3

SCHEMA = """
CREATE TABLE IF NOT EXISTS scans (
  scan_id VARCHAR, unit VARCHAR, scanner VARCHAR, scanner_version VARCHAR, database_time VARCHAR,
  sarif VARCHAR, results INTEGER, started VARCHAR);
CREATE TABLE IF NOT EXISTS observations (
  scan_id VARCHAR, finding_id VARCHAR, fingerprint VARCHAR, unit VARCHAR, file VARCHAR, line INTEGER,
  rule VARCHAR, weakness_class VARCHAR, cwe VARCHAR, severity VARCHAR, scanner VARCHAR,
  scanner_version VARCHAR, database_time VARCHAR, advisories VARCHAR[], package VARCHAR, version VARCHAR,
  message VARCHAR);
CREATE TABLE IF NOT EXISTS findings (
  finding_id VARCHAR PRIMARY KEY, unit VARCHAR, file VARCHAR, line INTEGER, weakness_class VARCHAR,
  cwe VARCHAR, severity VARCHAR, rules VARCHAR[], sources VARCHAR[], advisories VARCHAR[], package VARCHAR,
  version VARCHAR, dependency_path VARCHAR[], status VARCHAR, first_seen VARCHAR, last_seen VARCHAR,
  closed_at VARCHAR);
CREATE TABLE IF NOT EXISTS history (finding_id VARCHAR, scan_id VARCHAR, status VARCHAR, seen_at VARCHAR);
"""


@dataclass
class Group:
    unit: str
    file: str
    line: int
    weakness_class: str
    cwe: str
    package: str
    version: str
    members: list[Finding] = field(default_factory=list)

    @property
    def is_dependency(self) -> bool:
        return self.weakness_class == "vulnerable-dependency"

    def key(self) -> str:
        if self.is_dependency:
            material = f"dep|{self.unit}|{normalise_package(self.package)}|{self.version}"
        else:
            source = ROOT / self.file
            lines = source.read_text(encoding="utf-8", errors="replace").splitlines() if source.is_file() else []
            material = f"code|{self.unit}|{self.file}|{self.weakness_class}|{window(lines, self.line)}"
        return hashlib.sha256(material.encode("utf-8")).hexdigest()[:20]


def normalise_package(name: str) -> str:
    """log4j-core and org.apache.logging.log4j:log4j-core are the same package to the store."""
    return name.split(":")[-1].split("/")[-1].lower()


def merge(findings: list[Finding]) -> list[Group]:
    ordered = sorted(findings, key=lambda f: (PRIORITY.index(f.scanner) if f.scanner in PRIORITY else 99, f.line))
    groups: list[Group] = []
    for f in ordered:
        home = None
        for g in groups:
            if g.unit != f.unit:
                continue
            if f.weakness_class == "vulnerable-dependency" and g.is_dependency:
                if normalise_package(g.package) == normalise_package(f.package) and g.version == f.version:
                    home = g
                    break
            elif (
                not g.is_dependency
                and g.file == f.file
                and g.weakness_class == f.weakness_class
                and abs(g.line - f.line) <= LINE_SLACK
            ):
                home = g
                break
        if home is None:
            home = Group(f.unit, f.file, f.line, f.weakness_class, f.cwe, f.package, f.version)
            groups.append(home)
        home.members.append(f)
        if not home.cwe and f.cwe:
            home.cwe = f.cwe
    return groups


def worst(severities: list[str]) -> str:
    return min(severities, key=SEVERITIES.index)


class Store:
    def __init__(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self.db = duckdb.connect(str(path))
        self.db.execute(SCHEMA)

    def close(self) -> None:
        self.db.close()

    def ingest(
        self,
        scan_id: str,
        records: list[ScanRecord],
        findings: list[Finding],
        units: list[str],
        at: str,
        sboms: Path | None = None,
    ) -> dict[str, int]:
        """Record one scan and move every finding of the scanned units through its lifecycle."""
        if not records:
            raise ValueError("refusing to ingest a scan that ran no scanner")
        for r in records:
            self.db.execute(
                "INSERT INTO scans VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                [scan_id, r.unit, r.scanner, r.scanner_version, r.database_time, r.sarif, r.results, r.started],
            )
        groups = merge(findings)
        seen: set[str] = set()
        counts = {"new": 0, "open": 0, "reopened": 0, "fixed": 0}
        for g in groups:
            fid = g.key()
            seen.add(fid)
            for f in g.members:
                self.db.execute(
                    "INSERT INTO observations VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                    [
                        scan_id,
                        fid,
                        f.fingerprint,
                        f.unit,
                        f.file,
                        f.line,
                        f.rule,
                        f.weakness_class,
                        f.cwe,
                        f.severity,
                        f.scanner,
                        f.scanner_version,
                        f.database_time,
                        f.advisories,
                        f.package,
                        f.version,
                        f.message,
                    ],
                )
            advisories = sorted({a for f in g.members for a in f.advisories})
            path: list[str] = []
            if g.is_dependency:
                eco = ecosystem_of(g.unit, g.package)
                sbom = sboms / f"{g.unit}.cdx.json" if sboms else None
                tree = sboms / f"{g.unit}.gradle-tree.txt" if sboms else None
                path = deppath.resolve(ROOT / "estate" / g.unit, package_name(g.package, eco), eco, sbom, tree)
            row = self.db.execute("SELECT status FROM findings WHERE finding_id = ?", [fid]).fetchone()
            if row is None:
                status = "new"
                self.db.execute(
                    "INSERT INTO findings VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                    [
                        fid,
                        g.unit,
                        g.file,
                        g.line,
                        g.weakness_class,
                        g.cwe,
                        worst([f.severity for f in g.members]),
                        sorted({f.rule for f in g.members}),
                        sorted({f.scanner for f in g.members}),
                        advisories,
                        g.package,
                        g.version,
                        path,
                        status,
                        at,
                        at,
                        None,
                    ],
                )
            else:
                status = {"fixed": "reopened", "mitigated": "mitigated"}.get(row[0], "open")
                self.db.execute(
                    "UPDATE findings SET line = ?, severity = ?, rules = ?, sources = ?, advisories = ?, "
                    "dependency_path = ?, status = ?, last_seen = ?, closed_at = NULL WHERE finding_id = ?",
                    [
                        g.line,
                        worst([f.severity for f in g.members]),
                        sorted({f.rule for f in g.members}),
                        sorted({f.scanner for f in g.members}),
                        advisories,
                        path,
                        status,
                        at,
                        fid,
                    ],
                )
            counts[status if status in counts else "open"] += 1
            self.db.execute("INSERT INTO history VALUES (?, ?, ?, ?)", [fid, scan_id, status, at])
        scanned = {(r.unit, r.scanner) for r in records}
        open_rows = self.db.execute(
            "SELECT finding_id, unit, sources FROM findings WHERE status IN ('new', 'open', 'reopened')"
        ).fetchall()
        for fid, unit, sources in open_rows:
            if fid in seen or unit not in units:
                continue
            if not all((unit, s) in scanned for s in sources):
                continue
            self.db.execute("UPDATE findings SET status = 'fixed', closed_at = ? WHERE finding_id = ?", [at, fid])
            self.db.execute("INSERT INTO history VALUES (?, ?, 'fixed', ?)", [fid, scan_id, at])
            counts["fixed"] += 1
        return counts

    def set_status(self, finding_id: str, status: str, scan_id: str, at: str) -> None:
        self.db.execute("UPDATE findings SET status = ? WHERE finding_id = ?", [status, finding_id])
        self.db.execute("INSERT INTO history VALUES (?, ?, ?, ?)", [finding_id, scan_id, status, at])

    def rows(self, sql: str, params: list[Any] | None = None) -> list[dict[str, Any]]:
        cur = self.db.execute(sql, params or [])
        cols = [d[0] for d in cur.description]
        return [dict(zip(cols, r, strict=True)) for r in cur.fetchall()]

    def snapshot(self, folder: Path) -> list[Path]:
        folder.mkdir(parents=True, exist_ok=True)
        written = []
        for table in ("findings", "history", "scans"):
            out = folder / f"{table}.parquet"
            self.db.execute(f"COPY (SELECT * FROM {table} ORDER BY ALL) TO '{out.as_posix()}' (FORMAT PARQUET)")
            written.append(out)
        return written


def ecosystem_of(unit: str, package: str) -> str:
    if unit in {"claims-intake", "eligibility-api", "remit-batch"}:
        return "Maven"
    if unit in {"audit-export", "recon-etl", "edge-jobs"}:
        return "PyPI"
    if unit == "member-portal":
        return "npm"
    if unit == "rules-service":
        return "NuGet"
    return ""


def package_name(package: str, ecosystem: str) -> str:
    if ecosystem == "Maven" and ":" not in package:
        return package
    return package


def dump(findings: list[Finding]) -> str:
    return json.dumps([f.__dict__ for f in findings], indent=1)
