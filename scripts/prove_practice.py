"""Prove the practice checkers: each fails the starter, fails a wrong answer and passes the reference answer.

Usage:
  python scripts/prove_practice.py --answers <checkout of the answers branch> --out evidence/practice/<name>.json
      [--groups powershell,python,sql,java,units,deps,images] [--no-rescan]

The units group covers the practice findings in the other estate units. It runs each unit's
practice suite on main and on the answers tree, reads the verdict of each item's own test
from the test report, and rescans the unit in the answers tree. Items with no practice test
(DP-01 to DP-03) are proven by the rescan alone.

The deps group covers the practice dependencies. Each one must be found on the main scan,
be gone from the rescan of its unit in the answers tree, and the unit must still build and
pass its own unit tests there.

The images group covers the practice base images. A newer image still has scanner findings,
so the proof is policy/eol.yaml instead: the base image on main has ended and the one in
the answers tree is supported on the day of the run.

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
import xml.etree.ElementTree as ET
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
OTHER_UNITS = ("audit-export", "recon-etl", "edge-jobs", "provider-sync", "member-portal", "rules-service", "deploy")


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
    # Scan with this branch's pinned rule packs. The answers branch follows main,
    # which can lag a re-pin made on a pull request; the pins under test are these.
    if tree.resolve() != ROOT.resolve():
        (tree / "scan" / "rules.yaml").write_bytes((ROOT / "scan" / "rules.yaml").read_bytes())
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
        return {"ran": False, "error": (proc.stdout + proc.stderr)[-1500:]}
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
        return {"ran": False, "error": (proc.stdout + proc.stderr)[-1500:]}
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


def unit_items() -> list[dict[str, Any]]:
    data = yaml.safe_load((ROOT / "inventory" / "planted.yaml").read_text(encoding="utf-8"))
    items = data["items"] if isinstance(data, dict) else data
    return [i for i in items if i["kind"] == "practice" and i["unit"] in OTHER_UNITS and i["type"] == "code"]


def report_files(unit: Path) -> list[Path]:
    """Where scripts/estate.py leaves each runner's report for a unit."""
    if unit.name == "provider-sync":
        return [unit / "tests" / "pester-results.xml"]
    if unit.name == "member-portal":
        return [unit / "node-junit.xml"]
    if unit.name == "rules-service":
        return sorted((unit / "tests" / "TestResults").glob("*.trx"))
    return [unit / ".venv" / "junit.xml"]


def case_results(files: list[Path]) -> dict[str, bool]:
    """Test name to passed, from JUnit or TRX reports."""
    results: dict[str, bool] = {}
    for f in files:
        root = ET.parse(f).getroot()
        for case in root.iter("testcase"):
            failed = case.find("failure") is not None or case.find("error") is not None
            results[f"{case.get('classname', '')}.{case.get('name', '')}"] = not failed
        for el in root.iter():
            if el.tag.endswith("UnitTestResult"):
                results[el.get("testName", "")] = el.get("outcome") == "Passed"
    return results


def unit_practice(tree: Path, unit: str) -> tuple[dict[str, bool], str]:
    """Run a unit's practice suite in a tree and return each test's result."""
    for f in report_files(tree / "estate" / unit):
        f.unlink(missing_ok=True)
    out = Path(tempfile.mkdtemp(prefix="kc-units-"))
    proc = subprocess.run(
        [sys.executable, str(tree / "scripts" / "estate.py"), unit, "--practice", "--out", str(out)],
        cwd=tree,
        capture_output=True,
        text=True,
        check=False,
    )
    files = [f for f in report_files(tree / "estate" / unit) if f.exists()]
    if not files:
        return {}, (proc.stdout + proc.stderr)[-1500:]
    return case_results(files), ""


def verdict(results: dict[str, bool], token: str, error: str) -> dict[str, Any]:
    names = [n for n in results if token.lower() in n.lower()]
    if not names:
        return {"verdict": "CANNOT RUN", "tests": [], "error": error or f"no test named for {token}"}
    passed = all(results[n] for n in names)
    return {"verdict": "PASS" if passed else "FAIL", "tests": sorted(names)}


def units(answers: Path, do_rescan: bool) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    main_card = json.loads((ROOT / "evidence" / "scorecard" / "20261210-b.json").read_text(encoding="utf-8"))
    items = unit_items()
    # Rescan first, so the scanners see the answers as committed and not the
    # virtual environments and build outputs that the practice suites leave behind.
    scans: dict[str, Any] = {}
    if do_rescan:
        for unit in sorted({i["unit"] for i in items}):
            scans[unit] = rescan(answers, unit)
            if scans[unit]["ran"]:
                print(f"rescan {unit}: ran", flush=True)
            else:
                print(f"rescan {unit}: did not run\n{scans[unit]['error']}", flush=True)
    runs: dict[tuple[str, str], tuple[dict[str, bool], str]] = {}
    for unit in sorted({i["unit"] for i in items if i.get("check")}):
        runs[("main", unit)] = unit_practice(ROOT, unit)
        runs[("answers", unit)] = unit_practice(answers, unit)
        print(f"practice suite {unit}: main and answers ran", flush=True)
    rows = []
    for i in items:
        found_on_main = i["id"] in main_card["found_by_any_scanner"]
        scan = scans.get(i["unit"])
        clean = None if not scan or not scan["ran"] else i["id"] not in scan["found_by_any_scanner"]
        row: dict[str, Any] = {"item": i["id"], "group": "units", "unit": i["unit"], "class": i["class"]}
        row["found_on_main_scan"] = found_on_main
        row["rescan_clean"] = clean
        if i.get("check"):
            main_results, main_error = runs[("main", i["unit"])]
            answer_results, answer_error = runs[("answers", i["unit"])]
            row["main"] = verdict(main_results, str(i["check"]), main_error)
            row["answer"] = verdict(answer_results, str(i["check"]), answer_error)
            row["ok"] = row["main"]["verdict"] == "FAIL" and row["answer"]["verdict"] == "PASS" and clean is not False
            if do_rescan and clean is None:
                row["ok"] = False
            line = f"main {row['main']['verdict']:<4} answer {row['answer']['verdict']:<4}"
        else:
            # No practice test: the proof is that a scanner found it on main and the rescan of the answers does not.
            # An item no scanner found on main cannot be proven this way, so it is recorded as unproven, not as ok.
            row["ok"] = (clean is True) if found_on_main else None
            line = f"no test, found on main {found_on_main}, rescan clean {clean}"
        mark = "unproven" if row["ok"] is None else "ok" if row["ok"] else "NOT OK"
        print(f"{i['id']:<6} {line} {mark}", flush=True)
        rows.append(row)
    return rows, {u: {k: v for k, v in s.items() if k != "found_by_any_scanner"} for u, s in scans.items()}


def dep_items() -> list[dict[str, Any]]:
    data = yaml.safe_load((ROOT / "inventory" / "planted.yaml").read_text(encoding="utf-8"))
    items = data["items"] if isinstance(data, dict) else data
    return [i for i in items if i["kind"] == "practice" and i["type"] == "dependency"]


def unit_suite(tree: Path, unit: str) -> dict[str, Any]:
    """Build a unit in a tree and run its own unit tests: an upgrade must not break it."""
    out = Path(tempfile.mkdtemp(prefix="kc-deps-"))
    proc = subprocess.run(
        [sys.executable, str(tree / "scripts" / "estate.py"), unit, "--out", str(out)],
        cwd=tree,
        capture_output=True,
        text=True,
        check=False,
    )
    files = list(out.glob(f"{unit}.json"))
    run = json.loads(files[0].read_text(encoding="utf-8")) if files else {}
    return {
        "passed": proc.returncode == 0,
        "tests": run.get("tests", 0),
        "failures": run.get("failures"),
        "runtime": run.get("runtime"),
        "error": "" if proc.returncode == 0 else (proc.stdout + proc.stderr)[-1500:],
    }


def deps(answers: Path, do_rescan: bool) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Practice dependencies: found on main, gone from the rescan of the answers, unit tests still pass."""
    main_card = json.loads((ROOT / "evidence" / "scorecard" / "20261210-b.json").read_text(encoding="utf-8"))
    items = dep_items()
    unit_names = sorted({i["unit"] for i in items})
    scans: dict[str, Any] = {}
    if do_rescan:
        for unit in unit_names:
            scans[unit] = rescan(answers, unit)
            if scans[unit]["ran"]:
                print(f"rescan {unit}: ran", flush=True)
            else:
                print(f"rescan {unit}: did not run\n{scans[unit]['error']}", flush=True)
    suites = {}
    for unit in unit_names:
        suites[unit] = unit_suite(answers, unit)
        state = "pass" if suites[unit]["passed"] else "FAIL\n" + suites[unit]["error"]
        print(f"unit tests {unit} on the answers tree: {suites[unit]['tests']} tests, {state}", flush=True)
    rows = []
    for i in items:
        found_on_main = i["id"] in main_card["found_by_any_scanner"]
        scan = scans.get(i["unit"])
        clean = None if not scan or not scan["ran"] else i["id"] not in scan["found_by_any_scanner"]
        suite = suites[i["unit"]]
        row: dict[str, Any] = {
            "item": i["id"],
            "group": "deps",
            "unit": i["unit"],
            "class": i["class"],
            "package": i["package"],
            "found_on_main_scan": found_on_main,
            "rescan_clean": clean,
            "unit_tests_pass": suite["passed"],
        }
        row["ok"] = (clean is True and suite["passed"]) if found_on_main else None
        mark = "unproven" if row["ok"] is None else "ok" if row["ok"] else "NOT OK"
        line = f"found on main {found_on_main}, rescan clean {clean}, unit tests pass {suite['passed']}"
        print(f"{i['id']:<6} {i['package']:<45} {line} {mark}", flush=True)
        rows.append(row)
    trimmed = {u: {k: v for k, v in s.items() if k != "found_by_any_scanner"} for u, s in scans.items()}
    for unit, suite in suites.items():
        trimmed.setdefault(unit, {})["unit_suite"] = {k: v for k, v in suite.items() if k != "error"}
    return rows, trimmed


def images(answers: Path) -> list[dict[str, Any]]:
    """Practice base images: ended on main by policy/eol.yaml, supported in the answers tree."""
    sys.path.insert(0, str(ROOT))
    from policy.eol import check_tree

    data = yaml.safe_load((ROOT / "inventory" / "planted.yaml").read_text(encoding="utf-8"))
    items = data["items"] if isinstance(data, dict) else data
    on = datetime.now(UTC).date()
    main_checks = {c.file: c for c in check_tree(ROOT, on)}
    answer_checks = {c.file: c for c in check_tree(answers, on)}
    suite = unit_suite(answers, "deploy")
    print(f"deploy unit tests on the answers tree: {'pass' if suite['passed'] else 'FAIL'}", flush=True)
    rows = []
    for i in items:
        if i["kind"] != "practice" or i["type"] != "image":
            continue
        main, answer = main_checks.get(i["file"]), answer_checks.get(i["file"])
        row: dict[str, Any] = {
            "item": i["id"],
            "group": "images",
            "unit": i["unit"],
            "class": i["class"],
            "checked_on": on.isoformat(),
            "main": {"image": main.image, "verdict": main.verdict, "ended": main.ended} if main else None,
            "answer": {"image": answer.image, "verdict": answer.verdict, "ended": answer.ended} if answer else None,
        }
        row["unit_tests_pass"] = suite["passed"]
        row["ok"] = bool(
            main and answer and main.verdict == "ended" and answer.verdict == "supported" and suite["passed"]
        )
        mark = "ok" if row["ok"] else "NOT OK"
        m = f"{main.image} {main.verdict}" if main else "missing"
        a = f"{answer.image} {answer.verdict}" if answer else "missing"
        print(f"{i['id']:<6} main {m}, answer {a} {mark}", flush=True)
        rows.append(row)
    return rows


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
            java_rows, java_scans = java(answers, not args.no_rescan)
            rows += java_rows
            scans.update(java_scans)
        elif g == "units":
            unit_rows, unit_scans = units(answers, not args.no_rescan)
            rows += unit_rows
            scans.update(unit_scans)
        elif g == "images":
            rows += images(answers)
        elif g == "deps":
            dep_rows, dep_scans = deps(answers, not args.no_rescan)
            rows += dep_rows
            scans.update(dep_scans)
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
        "ok": sum(1 for r in rows if r["ok"] is True),
        "total": sum(1 for r in rows if r["ok"] is not None),
        "unproven": [r["item"] for r in rows if r["ok"] is None],
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    unproven = f", {len(result['unproven'])} with no way to prove here" if result["unproven"] else ""
    print(f"{result['ok']} of {result['total']} checkers proven{unproven}; written {args.out}")
    return 0 if result["ok"] == result["total"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
