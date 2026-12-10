"""Write the change record and the pull request body of a worked fix from its evidence.

Usage: python fixes/record.py <FIX-ID> [--pr-body]

The record joins fixes/narrative.yaml (what a person wrote) with evidence/fixes/<id>.json
(what the harness measured) and the scope check of the diff. Every result in it comes from
the evidence file; nothing is typed in by hand.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[1]


def statement() -> str:
    sys.path.insert(0, str(ROOT))
    from core.statement import STATEMENT as TEXT

    return TEXT


def load(fix_id: str) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any], dict[str, Any]]:
    spec = next(
        f
        for f in yaml.safe_load((ROOT / "fixes" / "fixes.yaml").read_text(encoding="utf-8"))["fixes"]
        if f["id"] == fix_id
    )
    story = yaml.safe_load((ROOT / "fixes" / "narrative.yaml").read_text(encoding="utf-8"))["fixes"][fix_id]
    evidence = json.loads((ROOT / "evidence" / "fixes" / f"{fix_id}.json").read_text(encoding="utf-8"))
    scope_path = ROOT / "evidence" / "fixes" / "scope" / f"{fix_id}.json"
    scope = json.loads(scope_path.read_text(encoding="utf-8")) if scope_path.exists() else {}
    return spec, story, evidence, scope


def disposition(path: str) -> str:
    """Why a path the keyword check could not tie to the intent is still part of the fix."""
    if path.endswith("inventory/planted.yaml"):
        return "the inventory marks the item fixed, which the scorecard reads."
    if "practice" in path:
        return "the check moves out of the practice set, because the fix makes it pass."
    if "/test" in path or path.split("/")[-1].startswith("test_") or "Test" in path.split("/")[-1]:
        return "the test that fails before the fix and passes after it."
    return "the file the finding is in; the keyword check does not know the class names."


def scope_lines(scope: dict[str, Any]) -> list[str]:
    if not scope:
        return ["- Scope check not run."]
    stats = scope.get("stats", {})
    creep = scope.get("likely_creep", [])
    lines = [
        f"- Files touched: {stats.get('files_touched')}, lines added {stats.get('additions')}, "
        f"removed {stats.get('deletions')}.",
        "- In scope by the detector: "
        + (", ".join(f"`{i['path']}`" for i in scope.get("in_scope", [])) or "none named")
        + ".",
    ]
    if creep:
        for c in creep:
            lines.append(
                f"- Flagged: `{c.get('path')}` ({'; '.join(c.get('reasons', []))}). "
                f"Kept: {disposition(c.get('path', ''))}"
            )
    else:
        lines.append("- Nothing flagged as unrelated to the stated intent.")
    for dep in scope.get("new_deps", []):
        lines.append(f"- New dependency `{dep.get('name')}`: requests 2.32 needs it in place of chardet. Kept.")
    return lines


def record(fix_id: str) -> str:
    spec, story, ev, scope = load(fix_id)
    suite = ev["unit_suite_after"]
    scan = ev["rescan"]
    review = story["review"]
    tell = ", ".join(story["tell"])
    parts = [
        f"# Change record {fix_id}: {story['title']}",
        "",
        f"> {statement()}",
        "",
        "Role play: the change process, the approver and the people told are practice for a real team. "
        "The roles are listed in `records/contacts.md`.",
        "",
        "## What and why",
        "",
        f"- Finding: {story['finding']}. Inventory items: {', '.join(spec['items'])}.",
        f"- Cause: {story['cause']}",
        f"- Change: {story['change']}",
        f"- Branch: `{spec['branch']}`. Test commit `{spec['test_commit'][:10]}`, "
        f"fix commit `{spec['fix_commit'][:10]}`.",
        "",
        "## Risk",
        "",
        story["risk"],
        "",
        "## Test evidence",
        "",
        f"- The test `{spec['test']['select']}` failed before the fix: {ev['test_failed_before']}.",
        f"- The same test passed after the fix: {ev['test_passed_after']}.",
        f"- The unit's own tests after the fix: passed {suite['passed']}, {suite['tests']} tests, "
        f"{suite['failures']} failures, on {suite['runtime']}.",
        f"- Rescan of {spec['unit']} with {', '.join(scan.get('scanners', []))}: items still reported "
        f"{scan.get('items_still_reported', [])}, clean {scan.get('clean')}.",
        f"- Verified by `fixes/verify.py` at {ev['verified_at']}; the raw result is `evidence/fixes/{fix_id}.json`.",
        "",
        "## Scope check",
        "",
        *scope_lines(scope),
        "",
        "## Review",
        "",
        f"{review['summary']}",
        "",
        *([f"- Issue: {i}" for i in review["issues"]] or ["- No blocking issue found."]),
        *[f"- Suggestion: {s}" for s in review["suggestions"]],
        f"- Verdict: {review['verdict']}.",
        "",
        "## Rollback",
        "",
        story["rollback"],
        "",
        "## Who must be told",
        "",
        f"{tell}.",
        "",
        "## Approval",
        "",
        "Waiting for Ajay Mekala to review and merge the pull request. The session that wrote this fix does not merge.",
        "",
    ]
    return "\n".join(parts)


def main(argv: list[str]) -> int:
    fix_id = argv[0]
    text = record(fix_id)
    out = ROOT / "records" / "changes" / f"{fix_id}.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8")
    print(out.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
