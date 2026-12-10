"""Ingest one scan folder into the findings store and write the snapshot and the evidence.

Usage: python -m scan.ingest <scan_id> [--db scan/work/findings.duckdb]
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from scan import sarif
from scan.model import Finding, ScanRecord
from scan.store import Store

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "scan" / "work"


def load_scan(scan_id: str) -> tuple[list[ScanRecord], list[str]]:
    data = json.loads((WORK / scan_id / "scans.json").read_text(encoding="utf-8"))
    return [ScanRecord(**r) for r in data["records"]], list(data["failed"])


def read_findings(records: list[ScanRecord]) -> list[Finding]:
    found: list[Finding] = []
    for r in records:
        found += sarif.read(
            ROOT / r.sarif,
            unit=r.unit,
            scanner=r.scanner,
            scanner_version=r.scanner_version,
            database_time=r.database_time,
            scan_root=ROOT / "estate" / r.unit,
            repo_root=ROOT,
        )
    return found


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("scan_id")
    parser.add_argument("--db", default=str(WORK / "findings.duckdb"))
    parser.add_argument("--snapshot", default="results/findings")
    args = parser.parse_args(argv)
    records, failed = load_scan(args.scan_id)
    if failed:
        print("refusing to ingest a scan with failed scanners:\n" + "\n".join(failed))
        return 1
    findings = read_findings(records)
    units = sorted({r.unit for r in records})
    at = max(r.started for r in records)
    store = Store(Path(args.db))
    counts = store.ingest(args.scan_id, records, findings, units, at, sboms=ROOT / "evidence" / "sbom")
    store.snapshot(ROOT / args.snapshot)
    store.close()
    evidence = ROOT / "evidence" / "scans" / f"{args.scan_id}.json"
    evidence.parent.mkdir(parents=True, exist_ok=True)
    evidence.write_text(
        json.dumps(
            {
                "scan_id": args.scan_id,
                "units": units,
                "scanners": [
                    {k: getattr(r, k) for k in ("unit", "scanner", "scanner_version", "database_time", "results")}
                    for r in records
                ],
                "observations": len(findings),
                "lifecycle": counts,
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    print(f"ingested {len(findings)} observations from {len(records)} scans: {counts}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
