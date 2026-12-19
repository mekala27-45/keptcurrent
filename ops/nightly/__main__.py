"""Usage: python -m ops.nightly --findings PARQUET --feeds DIR --write SNAPSHOT [--last SNAPSHOT]
                                [--baseline PARQUET --baseline-feeds DIR] [--open-issues] [--run-url URL]

Builds tonight's snapshot from the findings a scan just wrote and the feeds just fetched,
compares it with last night's snapshot, and prints what changed per unit. With no snapshot
from last night, the committed findings snapshot is the baseline when one is given; with
neither, tonight is recorded as the baseline and nothing is compared.

Without --open-issues it prints the issues it would open and opens nothing.
"""

from __future__ import annotations

import argparse
import json
from datetime import date, datetime
from pathlib import Path
from typing import Any

import yaml

from ops.nightly import issues, night
from policy import feeds
from policy import status as policy_status

ROOT = Path(__file__).resolve().parents[2]


def kev_version(feeds_dir: Path) -> str:
    lock = feeds.load_lock(feeds_dir / "feeds.lock.json")
    version, _ = feeds.parse_kev(json.loads(feeds.read_raw(feeds_dir, "kev.json.gz", lock)))
    return version


def snapshot_of(
    parquet: Path,
    feeds_dir: Path,
    as_of: date,
    carry: dict[str, Any] | None,
    source: str,
) -> dict[str, Any]:
    policy = yaml.safe_load((ROOT / "policy" / "policy.yaml").read_text(encoding="utf-8"))
    mitigations = policy_status.load_mitigations(ROOT / "policy" / "mitigations")
    rows = night.read_parquet(parquet)
    prios = policy_status.priorities(rows, feeds_dir)
    return night.build(
        rows,
        as_of=as_of,
        policy=policy,
        mitigations=mitigations,
        prios=prios,
        carry=carry,
        source=source,
        kev_catalog=kev_version(feeds_dir),
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--findings", required=True, help="findings.parquet written by tonight's scan")
    parser.add_argument("--feeds", required=True, help="feeds folder fetched tonight")
    parser.add_argument("--write", required=True, help="where tonight's snapshot goes")
    parser.add_argument("--last", help="last night's snapshot, if there is one")
    parser.add_argument("--baseline", help="committed findings.parquet, used when there is no last night")
    parser.add_argument("--baseline-feeds", help="the feeds committed with the baseline")
    parser.add_argument("--as-of", default=date.today().isoformat())
    parser.add_argument("--source", default="local")
    parser.add_argument("--run-url", default="")
    parser.add_argument("--summary", help="write the changes as JSON here")
    parser.add_argument("--open-issues", action="store_true")
    args = parser.parse_args(argv)

    last = night.load(Path(args.last)) if args.last else None
    if last is None and args.baseline:
        rows = night.read_parquet(Path(args.baseline))
        seen = max(datetime.fromisoformat(str(r["last_seen"]).replace("Z", "+00:00")).date() for r in rows)
        last = snapshot_of(
            Path(args.baseline), Path(args.baseline_feeds or args.feeds), seen, None, f"committed {args.baseline}"
        )
        print(f"no snapshot from last night; comparing with the committed snapshot of {last['as_of']}")
    tonight = snapshot_of(Path(args.findings), Path(args.feeds), date.fromisoformat(args.as_of), last, args.source)
    night.save(Path(args.write), tonight)
    print(f"tonight {tonight['as_of']}: {len(tonight['findings'])} open findings; catalog {tonight['kev_catalog']}")

    if last is None:
        print("no snapshot from last night and no baseline: tonight is the baseline. No issue opened.")
        changes: list[night.UnitChange] = []
    else:
        changes = night.compare(last, tonight)
        closed = night.closed_since(last, tonight)
        print(f"compared with {last['as_of']} ({last['source']}): {len(closed)} findings no longer open")
        for c in changes:
            print(
                f"{c.unit:16} new {len(c.new):4} crossed grace {len(c.crossed_grace):4} "
                f"newly known exploited {len(c.newly_known_exploited):4}"
            )
        if not changes:
            print("nothing changed since last night. No issue opened.")
    if args.summary:
        Path(args.summary).write_text(
            json.dumps(
                {
                    "as_of": tonight["as_of"],
                    "compared_with": last["as_of"] if last else None,
                    "changes": night.as_dict(changes),
                },
                indent=1,
            )
            + "\n",
            encoding="utf-8",
        )
    if not changes:
        return 0
    last_as_of = last["as_of"] if last else ""
    if not args.open_issues:
        print(f"dry run: {len(changes)} units would get an issue; nothing was opened")
        for c in changes:
            print(f"\n----- {issues.title(c.unit, tonight['as_of'])}")
            print(issues.body(c, tonight, last_as_of, args.run_url))
        return 0
    for line in issues.report(issues.GitHub.from_env(), changes, tonight, last_as_of, args.run_url):
        print(line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
