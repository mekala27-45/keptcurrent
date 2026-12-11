"""Nightly report: paid totals per provider from the day's export. Port of New-DailyReport.ps1.

The output must match the PowerShell job byte for byte on the same input. Four things had to be copied on
purpose, and each one is in records/changes/M01.md:

- Case: Group-Object ignores case and keeps the first spelling it saw. Sort-Object sorts without case.
- Numbers: PowerShell turns a double into text with 15 significant digits, so 0.1 + 0.2 prints as 0.3.
- Line endings: the Windows job writes CRLF. The default here is CRLF so downstream readers see no change.
- Time zone: the Windows task ran at 02:00 local time on an Eastern machine. The Linux server runs on UTC,
  so the file date is taken in America/New_York, not from the server clock.

Exit codes are the same as the PowerShell job: 0 done, 2 input missing, 3 input malformed.
"""

from __future__ import annotations

import argparse
import csv
import sys
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ZONE = ZoneInfo("America/New_York")
HEADER = ("provider_id", "claims", "amount")
NEWLINES = {"crlf": "\r\n", "lf": "\n"}


def ps_number(value: float) -> str:
    """Format a double the way PowerShell converts it to a string."""
    return format(value, ".15G")


def totals(rows: list[dict[str, str]]) -> list[tuple[str, int, float]]:
    groups: dict[str, tuple[str, int, float]] = {}
    for row in rows:
        key = row["provider_id"].casefold()
        name, count, amount = groups.get(key, (row["provider_id"], 0, 0.0))
        groups[key] = (name, count + 1, amount + float(row["amount"]))
    return sorted(groups.values(), key=lambda g: g[0].casefold())


def render(rows: list[dict[str, str]], newline: str = "\r\n") -> bytes:
    lines = [",".join(HEADER)] + [f"{name},{count},{ps_number(amount)}" for name, count, amount in totals(rows)]
    return (newline.join(lines) + newline).encode("utf-8")


def run_date(now: datetime | None = None) -> date:
    return (now or datetime.now(ZONE)).astimezone(ZONE).date()


def log(root: Path, job: str, message: str) -> None:
    folder = root / "logs"
    folder.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(ZONE).strftime("%Y-%m-%dT%H:%M:%S")
    with (folder / f"{job}.log").open("a", encoding="utf-8") as f:
        f.write(f"{stamp} {job} {message}\n")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--input", default="")
    parser.add_argument("--output-name", default="report")
    parser.add_argument("--date", help="yyyymmdd; default is today in America/New_York")
    parser.add_argument("--newline", choices=sorted(NEWLINES), default="crlf")
    args = parser.parse_args(argv)

    stamp = args.date or run_date().strftime("%Y%m%d")
    source = args.root / (args.input or f"out/export/claims-{stamp}.csv")
    if not source.exists():
        log(args.root, args.output_name, f"input not found: {source}")
        return 2
    try:
        with source.open(newline="", encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
        body = render(rows, NEWLINES[args.newline])
    except (KeyError, ValueError) as exc:
        log(args.root, args.output_name, f"input malformed: {exc}")
        return 3
    folder = args.root / "out" / "report"
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{args.output_name}-{stamp}.csv"
    path.write_bytes(body)
    log(args.root, args.output_name, f"wrote {body.count(NEWLINES[args.newline].encode()) - 1} provider rows to {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
