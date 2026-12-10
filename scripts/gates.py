"""Run every commit gate: dashes, statement, company, identifiers, pins, ledger, claims.

Usage: uv run python scripts/gates.py [--write]

--write renders the documents from the manifest and the ledger first. Without it the
claim gate only compares, and fails on any drift.
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Callable
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from core import gates  # noqa: E402
from core.ledger import Ledger  # noqa: E402
from core.manifest import Manifest  # noqa: E402
from core.render import Renderer, check_templates, discover  # noqa: E402

MANIFEST = ROOT / "results" / "manifest.json"
LEDGER = ROOT / "evidence" / "ledger.yaml"


def claims(write: bool) -> str:
    manifest = Manifest.load(MANIFEST)
    ledger = Ledger.load(LEDGER)
    problems = ledger.problems(ROOT)
    problems += check_templates(ROOT)
    renderer = Renderer(ROOT, manifest, ledger, discover(ROOT))
    if write:
        renderer.write_all()
    problems += [f"{d.output} drifted from its template:\n{d.diff}" for d in renderer.check_all()]
    if problems:
        raise gates.GateError("claim gate failed:\n" + "\n".join(problems))
    return f"{len(renderer.targets)} documents match the manifest and the ledger"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true", help="render documents before checking")
    args = parser.parse_args()
    failed = 0
    steps: list[tuple[str, Callable[[], str]]] = [
        ("claims", lambda: claims(args.write)),
        ("dashes", lambda: f"{gates.check_dashes(ROOT)} files, no em or en dash"),
        ("statement", lambda: f"present on {gates.check_statement(ROOT)} surfaces"),
        ("company", lambda: f"{gates.check_company(ROOT)} files, named only in the statement"),
        ("identifiers", lambda: f"{gates.check_identifiers(ROOT)} files, no real identifier"),
        ("pins", lambda: f"{gates.check_pins(ROOT)} pins, all by hash or digest and listed"),
    ]
    for name, step in steps:
        try:
            print(f"pass  {name}: {step()}")
        except (gates.GateError, AssertionError, KeyError, FileNotFoundError) as exc:
            failed += 1
            print(f"FAIL  {name}: {exc}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
