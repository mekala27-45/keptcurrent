"""Score each scanner against the planted inventory: found, missed, and reported but not planted.

Everything is compared as sets: sets of inventory item ids for found and missed, sets of
(file, line, rule) or (package, version) for extras, and sets of advisory ids when two
dependency scanners are compared. Raw counts of results are never compared, because one
scanner reports a package once and another reports it once per advisory.

Usage: python -m scan.scorecard <scan_id>
"""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from scan import ingest
from scan.model import Finding
from scan.runner import PLAN
from scan.store import normalise_package

ROOT = Path(__file__).resolve().parents[1]
SLACK = 3

# A scanner that reports the planted line under a neighbouring class has still found it.
# Bandit files weak hashes under CWE-327 and eval under CWE-78; Semgrep files a missing USER
# under CWE-269. The planted class and the reported class then differ but name the same flaw.
EQUIVALENT: dict[str, set[str]] = {
    "expression-injection": {"command-injection", "eval-injection"},
    "eval-injection": {"command-injection"},
    "unchecked-exit-code": {"command-injection"},
    "error-leak": {"swallowed-error"},
    "weak-hash": {"weak-cipher-mode"},
    "weak-cipher-mode": {"weak-hash"},
    "container-runs-as-root": {"privileged-container"},
    "privileged-container": {"container-runs-as-root"},
}


@dataclass
class Score:
    planted: set[str] = field(default_factory=set)
    found: set[str] = field(default_factory=set)
    extra: set[str] = field(default_factory=set)

    @property
    def missed(self) -> set[str]:
        return self.planted - self.found


def anchor_lines(item: dict[str, Any]) -> tuple[int, int] | None:
    """Current lines of the planted code, or None once a fix has removed it."""
    path = ROOT / item["file"]
    text = path.read_text(encoding="utf-8") if path.exists() else ""
    start = text.find(item["anchor"])
    if start < 0:
        return None
    first = text.count("\n", 0, start) + 1
    return first, first + item["anchor"].count("\n")


def scanners_for(unit: str) -> list[str]:
    return [s.split(":")[0] for s in PLAN.get(unit, []) if s != "sbom"]


def in_scope(item: dict[str, Any], scanner: str) -> bool:
    """Which items a scanner could ever report: code scanners see code, dependency scanners see packages."""
    if scanner not in scanners_for(item["unit"]):
        return False
    if item["type"] == "dependency":
        return scanner in {"osv-scanner", "grype"}
    if item["type"] == "image":
        return scanner == "grype"
    if scanner in {"osv-scanner", "grype"}:
        return False
    if scanner == "gitleaks":
        return bool(item["class"] == "hardcoded-credential")
    return True


def matches(item: dict[str, Any], f: Finding) -> bool:
    if f.unit != item["unit"]:
        return False
    if item["type"] == "dependency":
        return bool(
            f.weakness_class == "vulnerable-dependency"
            and normalise_package(f.package) == normalise_package(item["package"])
            and f.version == item["version"]
        )
    if item["type"] == "image":
        return bool(f.file == item["file"] and f.weakness_class == "vulnerable-dependency")
    if f.file != item["file"]:
        return False
    if f.weakness_class != item["class"] and f.weakness_class not in EQUIVALENT.get(item["class"], set()):
        return False
    span = anchor_lines(item)
    if span is None:
        return False
    lo, hi = span
    return lo - SLACK <= f.line <= hi + SLACK


def score(items: list[dict[str, Any]], findings: list[Finding], units: set[str]) -> dict[str, dict[str, Score]]:
    """scanner -> weakness class -> Score."""
    table: dict[str, dict[str, Score]] = defaultdict(lambda: defaultdict(Score))
    by_scanner: dict[str, list[Finding]] = defaultdict(list)
    for f in findings:
        by_scanner[f.scanner].append(f)
    scanners = {s for u in units for s in scanners_for(u)}
    for scanner in sorted(scanners):
        own = by_scanner.get(scanner, [])
        matched: set[int] = set()
        for item in items:
            if item["unit"] not in units or not in_scope(item, scanner):
                continue
            cell = table[scanner][item["class"]]
            cell.planted.add(item["id"])
            for i, f in enumerate(own):
                if matches(item, f):
                    cell.found.add(item["id"])
                    matched.add(i)
        for i, f in enumerate(own):
            if i in matched:
                continue
            key = (
                f"{f.package}@{f.version}"
                if f.weakness_class == "vulnerable-dependency"
                else f"{f.file}:{f.line}:{f.rule}"
            )
            table[scanner][f.weakness_class].extra.add(key)
    return table


def advisory_sets(findings: list[Finding]) -> dict[str, dict[str, list[str]]]:
    """Per unit: advisory ids only OSV-Scanner saw, only Grype saw, and both, on GHSA ids."""
    out: dict[str, dict[str, list[str]]] = {}
    units = {f.unit for f in findings if f.weakness_class == "vulnerable-dependency"}
    for unit in sorted(units):
        sets: dict[str, set[str]] = {}
        for scanner in ("osv-scanner", "grype"):
            sets[scanner] = {
                a
                for f in findings
                if f.unit == unit and f.scanner == scanner
                for a in f.advisories
                if a.startswith("GHSA")
            }
        out[unit] = {
            "only_osv": sorted(sets["osv-scanner"] - sets["grype"]),
            "only_grype": sorted(sets["grype"] - sets["osv-scanner"]),
            "both": sorted(sets["osv-scanner"] & sets["grype"]),
        }
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("scan_id")
    parser.add_argument("--out", default="evidence/scorecard")
    args = parser.parse_args(argv)
    records, failed = ingest.load_scan(args.scan_id)
    if failed:
        print("refusing to score a scan with failed scanners")
        return 1
    findings = ingest.read_findings(records)
    items = yaml.safe_load((ROOT / "inventory" / "planted.yaml").read_text(encoding="utf-8"))["items"]
    units = {r.unit for r in records}
    table = score(items, findings, units)
    rows = []
    for scanner, classes in sorted(table.items()):
        for cls, s in sorted(classes.items()):
            rows.append(
                {
                    "scanner": scanner,
                    "class": cls,
                    "planted": sorted(s.planted),
                    "found": sorted(s.found),
                    "missed": sorted(s.missed),
                    "extra": sorted(s.extra),
                }
            )
    planted_code = {i["id"] for i in items if i["unit"] in units}
    found_any = {x for r in rows for x in r["found"]}
    body = {
        "scan_id": args.scan_id,
        "units": sorted(units),
        "rows": rows,
        "items_in_scope": sorted(planted_code),
        "found_by_any_scanner": sorted(found_any),
        "missed_by_every_scanner": sorted(planted_code - found_any),
        "advisory_sets": advisory_sets(findings),
    }
    out = ROOT / args.out / f"{args.scan_id}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(body, indent=1) + "\n", encoding="utf-8")
    print(f"scorecard: {len(found_any)} of {len(planted_code)} planted items found by some scanner; written to {out}")
    for r in rows:
        if r["planted"]:
            print(
                f"  {r['scanner']:17} {r['class']:24} found {len(r['found'])}/{len(r['planted'])} "
                f"extra {len(r['extra'])}"
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
