"""Score CodeQL on the Java units against the planted inventory.

Usage: python -m scan.codeql_score SARIF [--baseline evidence/scorecard/20261210-b.json] [--out FILE]

SARIF is one file, or a folder holding exactly one, from a CodeQL database built from all
three units. Only planted code items whose code is still in the tree count: a worked fix
removed its code, so it cannot be found. A missing or empty SARIF file fails the run,
because a scan that did not run is never a pass.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import yaml

from scan import sarif, scorecard
from scan.model import Finding, ScanFailed

ROOT = Path(__file__).resolve().parents[1]
UNITS = ("claims-intake", "eligibility-api", "remit-batch")


def read_units(path: Path, units: tuple[str, ...] = UNITS) -> list[Finding]:
    """One CodeQL database covers the three builds, so its results are split by folder."""
    found: list[Finding] = []
    for unit in units:
        found += [
            f
            for f in sarif.read(
                path,
                unit=unit,
                scanner="codeql",
                scanner_version="",
                database_time="",
                scan_root=ROOT,
                repo_root=ROOT,
            )
            if f.file.startswith(f"estate/{unit}/")
        ]
    return found


def load_items() -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = yaml.safe_load((ROOT / "inventory" / "planted.yaml").read_text(encoding="utf-8"))[
        "items"
    ]
    return items


def in_tree(items: list[dict[str, Any]], units: tuple[str, ...]) -> list[dict[str, Any]]:
    return [i for i in items if i["unit"] in units and i["type"] == "code" and scorecard.anchor_lines(i) is not None]


def score(items: list[dict[str, Any]], findings: list[Finding]) -> dict[str, Any]:
    found = sorted({i["id"] for i in items for f in findings if scorecard.matches(i, f)})
    matched = {n for n, f in enumerate(findings) for i in items if scorecard.matches(i, f)}
    extra = sorted({f"{f.file}:{f.line}:{f.rule}" for n, f in enumerate(findings) if n not in matched})
    return {
        "planted": sorted(i["id"] for i in items),
        "found": found,
        "missed": sorted({i["id"] for i in items} - set(found)),
        "extra": extra,
        "results": len(findings),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("sarif")
    parser.add_argument("--baseline", default=str(ROOT / "evidence" / "scorecard" / "20261210-b.json"))
    parser.add_argument("--out")
    args = parser.parse_args(argv)
    items = in_tree(load_items(), UNITS)
    try:
        given = Path(args.sarif)
        files = sorted(given.glob("*.sarif")) if given.is_dir() else [given]
        if len(files) != 1:
            raise ScanFailed(f"expected one SARIF file at {given}, found {len(files)}")
        findings = read_units(files[0])
    except ScanFailed as exc:
        print(f"CodeQL did not run on every unit: {exc}")
        return 1
    body = score(items, findings)
    base = json.loads(Path(args.baseline).read_text(encoding="utf-8"))
    others = set(base["found_by_any_scanner"])
    body["found_only_by_codeql"] = sorted(set(body["found"]) - others)
    body["found_by_others_not_codeql"] = sorted((others & set(body["planted"])) - set(body["found"]))
    body["baseline"] = Path(args.baseline).name
    print(
        f"codeql: {len(body['found'])} of {len(body['planted'])} planted Java code items found; "
        f"{len(body['extra'])} other results; {body['results']} results in all"
    )
    print(f"found only by codeql: {body['found_only_by_codeql'] or 'none'}")
    print(f"found by the other scanners and not by codeql: {body['found_by_others_not_codeql'] or 'none'}")
    print(f"missed: {body['missed']}")
    for e in body["extra"]:
        print(f"other: {e}")
    if args.out:
        Path(args.out).write_text(json.dumps(body, indent=1) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
