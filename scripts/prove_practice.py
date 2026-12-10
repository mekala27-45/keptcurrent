"""Prove the practice checkers: each fails the starter, fails a wrong answer and passes the reference answer.

Usage:
  python scripts/prove_practice.py --answers <checkout of the answers branch> --out evidence/practice/<name>.json
      [--groups powershell,python,sql,java] [--no-rescan]

The reference answers live on the answers branch, so the caller checks that branch out
beside main and passes its path. For a Java practice finding the wrong answer is main
itself, and the answer is the same finding in the answers tree, followed by one rescan
per unit of the answers tree. The result file records every run and the commits used.
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[1]
PRACTICE = ROOT / "practice"
WRONG = ROOT / "tests" / "fixtures" / "practice" / "wrong"
ANSWER_FILE = {"powershell": "Solution.ps1", "python": "solution.py", "sql": "solution.sql"}
SPECIAL = {"PS07": "Solution.Tests.ps1", "PY07": "test_solution.py"}
JAVA_UNITS = ("claims-intake", "eligibility-api", "remit-batch")


def check(item: str, *extra: str) -> dict[str, Any]:
    proc = subprocess.run(
        [sys.executable, str(PRACTICE / "check.py"), item, *extra],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    first = (proc.stdout.strip().splitlines() or ["no output"])[0]
    verdict = "PASS" if proc.returncode == 0 else "CANNOT RUN" if proc.returncode == 2 else "FAIL"
    return {"verdict": verdict, "exit_code": proc.returncode, "first_line": first[:200]}


def git_head(path: Path) -> str:
    out = subprocess.run(["git", "-C", str(path), "rev-parse", "HEAD"], capture_output=True, text=True, check=False)
    return out.stdout.strip()


def drills(group: str, answers: Path) -> list[dict[str, Any]]:
    rows = []
    for folder in sorted((PRACTICE / group).glob("*-*")):
        if not folder.is_dir():
            continue
        item = folder.name.split("-")[0]
        name = SPECIAL.get(item, ANSWER_FILE[group])
        starter = check(item)
        wrong = check(item, "--solution", str(WRONG / group / folder.name / name))
        answer = check(item, "--solution", str(answers / "practice" / group / folder.name / name))
        ok = starter["verdict"] == "FAIL" and wrong["verdict"] == "FAIL" and answer["verdict"] == "PASS"
        rows.append({"item": item, "group": group, "starter": starter, "wrong": wrong, "answer": answer, "ok": ok})
        verdicts = f"starter {starter['verdict']:<4} wrong {wrong['verdict']:<4} answer {answer['verdict']:<4}"
        print(f"{item:<6} {verdicts} {'ok' if ok else 'NOT OK'}", flush=True)
    return rows


def java_items() -> list[dict[str, Any]]:
    data = yaml.safe_load((ROOT / "inventory" / "planted.yaml").read_text(encoding="utf-8"))
    items = data["items"] if isinstance(data, dict) else data
    return [i for i in items if i["kind"] == "practice" and i["unit"] in JAVA_UNITS and i.get("check")]


def rescan(tree: Path, unit: str) -> dict[str, Any]:
    tools = ROOT / "scan" / "tools"
    for sub in ("bin", ".venv", "spotbugs/lib"):
        target = tree / "scan" / "tools" / sub
        if target.is_symlink() and not target.exists():
            target.unlink()
        if not target.exists() and not target.is_symlink():
            target.parent.mkdir(parents=True, exist_ok=True)
            target.symlink_to(tools / sub)
    scan_id = f"answers-{unit}"
    env = {**os.environ, "PYTHONPATH": str(tree)}
    proc = subprocess.run(
        [sys.executable, "-m", "scan.runner", unit, "--scan-id", scan_id],
        cwd=tree,
        capture_output=True,
        text=True,
        env=env,
        check=False,
    )
    if proc.returncode:
        return {"ran": False, "error": (proc.stdout + proc.stderr)[-600:]}
    out = Path(tempfile.mkdtemp(prefix="kc-prove-"))
    proc = subprocess.run(
        [sys.executable, "-m", "scan.scorecard", scan_id, "--out", str(out)],
        cwd=tree,
        capture_output=True,
        text=True,
        env=env,
        check=False,
    )
    if proc.returncode:
        return {"ran": False, "error": (proc.stdout + proc.stderr)[-600:]}
    card = json.loads((out / f"{scan_id}.json").read_text(encoding="utf-8"))
    records = json.loads((tree / "scan" / "work" / scan_id / "scans.json").read_text(encoding="utf-8"))["records"]
    return {
        "ran": True,
        "scanners": sorted({f"{r['scanner']} {r['scanner_version']}" for r in records}),
        "found_by_any_scanner": card["found_by_any_scanner"],
    }


def java(answers: Path, do_rescan: bool) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    main_card = json.loads((ROOT / "evidence" / "scorecard" / "20261210-b.json").read_text(encoding="utf-8"))
    rows = []
    for i in java_items():
        main = check(i["id"], "--no-rescan")
        answer = check(i["id"], "--no-rescan", "--tree", str(answers))
        rows.append(
            {
                "item": i["id"],
                "group": "java",
                "unit": i["unit"],
                "class": i["class"],
                "found_on_main_scan": i["id"] in main_card["found_by_any_scanner"],
                "main": main,
                "answer": answer,
            }
        )
        print(f"{i['id']:<6} main {main['verdict']:<4} answer {answer['verdict']}", flush=True)
    scans: dict[str, Any] = {}
    if do_rescan:
        for unit in JAVA_UNITS:
            scans[unit] = rescan(answers, unit)
            print(f"rescan {unit}: {'ran' if scans[unit]['ran'] else 'did not run'}", flush=True)
    for r in rows:
        scan = scans.get(r["unit"])
        r["rescan_clean"] = None if not scan or not scan["ran"] else r["item"] not in scan["found_by_any_scanner"]
        r["ok"] = r["main"]["verdict"] == "FAIL" and r["answer"]["verdict"] == "PASS" and r["rescan_clean"] is not False
        if do_rescan and r["rescan_clean"] is None:
            r["ok"] = False
    return rows, {u: {k: v for k, v in s.items() if k != "found_by_any_scanner"} for u, s in scans.items()}


def tool_versions() -> dict[str, str]:
    versions = {"python": platform.python_version(), "os": f"{platform.system()} {platform.release()}"}
    if shutil.which("pwsh"):
        pester = "(Get-Module Pester -ListAvailable | Sort-Object Version | Select-Object -Last 1).Version"
        out = subprocess.run(
            ["pwsh", "-NoProfile", "-Command", f'"$($PSVersionTable.PSVersion) Pester $({pester})"'],
            capture_output=True,
            text=True,
            check=False,
        )
        versions["powershell"] = out.stdout.strip()
    return versions


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--answers", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--groups", default="powershell,python,sql,java")
    parser.add_argument("--no-rescan", action="store_true")
    args = parser.parse_args(argv)
    answers = args.answers.resolve()
    groups = args.groups.split(",")
    rows: list[dict[str, Any]] = []
    scans: dict[str, Any] = {}
    for g in groups:
        if g == "java":
            java_rows, scans = java(answers, not args.no_rescan)
            rows += java_rows
        else:
            rows += drills(g, answers)
    result = {
        "proved_at": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "main_commit": git_head(ROOT),
        "answers_commit": git_head(answers),
        "host": os.environ.get("RUNNER_NAME") or platform.node(),
        "tools": tool_versions(),
        "groups": groups,
        "rescans": scans,
        "items": rows,
        "ok": sum(1 for r in rows if r["ok"]),
        "total": len(rows),
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"{result['ok']} of {result['total']} checkers proven; written {args.out}")
    return 0 if result["ok"] == result["total"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
