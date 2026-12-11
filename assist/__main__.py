"""Command line for the assist flow. Each step is its own command, so a person sees and runs each one.

python -m assist propose  --repo R --work W --finding finding.json --cassette good.json
python -m assist dry-run  --repo R --work W --proposal ID
python -m assist approve  --repo R --work W --proposal ID --by "Ajay Mekala"
python -m assist apply    --repo R --work W --proposal ID
python -m assist audit    --work W
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from assist import audit
from assist.flow import Desk, Finding, Refused
from assist.providers import Cassette


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m assist", description="Assisted remediation, one step at a time.")
    parser.add_argument("step", choices=["propose", "dry-run", "approve", "apply", "audit"])
    parser.add_argument("--repo", type=Path, default=Path("."))
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--finding", type=Path)
    parser.add_argument("--cassette", type=Path)
    parser.add_argument("--proposal")
    parser.add_argument("--by", default="")
    args = parser.parse_args(argv)

    if args.step == "audit":
        for e in audit.read(args.work / "audit.jsonl"):
            print(
                f"{e['seq']:>3} {e['at']} {e['event']:<8} {e['outcome']:<16} {e['actor']:<12} {e.get('proposal', '')}"
            )
        problems = audit.verify(args.work / "audit.jsonl")
        print("chain: whole" if not problems else "chain: BROKEN " + "; ".join(problems))
        return 0 if not problems else 1

    desk = Desk(args.repo.resolve(), args.work.resolve())
    try:
        if args.step == "propose":
            if not args.finding or not args.cassette:
                parser.error("propose needs --finding and --cassette")
            finding = Finding(**json.loads(args.finding.read_text(encoding="utf-8")))
            p = desk.propose(finding, Cassette(args.cassette))
            print(f"proposed {p.id} for {finding.id}: {p.patch.rationale}")
        elif args.step == "dry-run":
            p = desk.dry_run(args.proposal)
            checks = {k: p.dry_run[k] for k in ("applied", "tests_passed", "rescan_clean")}
            print(f"dry run {'passed' if p.dry_run['passed'] else 'FAILED'} for {p.id}: {checks}")
            return 0 if p.dry_run["passed"] else 1
        elif args.step == "approve":
            p = desk.approve(args.proposal, args.by)
            print(f"approved {p.id} by {args.by}, bound to patch {p.patch_sha256[:12]}")
        else:
            p = desk.apply(args.proposal)
            already = audit.read(desk.log)[-1]["outcome"] == "already applied"
            verb = "already applied" if already else "applied"
            print(f"{verb} {p.id} on local branch {p.applied['branch']} at {p.applied['commit'][:10]}. Not pushed.")
    except Refused as err:
        print(f"refused: {err}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
