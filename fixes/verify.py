"""Prove a worked fix: its test fails before, passes after, the unit still passes, and the rescan is clean.

Usage: python fixes/verify.py <FIX-ID> [<FIX-ID> ...]

Each fix in fixes/fixes.yaml names its branch, the commit that adds the test, the test to
run, the unit and the inventory items it closes. The harness checks both commits out in
throwaway worktrees, runs the test at each, runs the unit's own tests and the scanners on
the fixed tree, and writes evidence/fixes/<FIX-ID>.json. It never merges anything.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[1]
WORKTREES = Path(os.environ.get("KEPTCURRENT_WORKTREES", "/tmp/keptcurrent-fixes"))
JDK = {"claims-intake": "8", "eligibility-api": "17", "remit-batch": "11"}


def sh(cmd: list[str], cwd: Path, env: dict[str, str] | None = None, timeout: int = 3600) -> tuple[int, str]:
    proc = subprocess.run(
        cmd, cwd=cwd, capture_output=True, text=True, env={**os.environ, **(env or {})}, check=False, timeout=timeout
    )
    return proc.returncode, (proc.stdout + proc.stderr)[-4000:]


def worktree(rev: str, name: str) -> Path:
    path = WORKTREES / name
    if path.exists():
        sh(["git", "worktree", "remove", "--force", str(path)], ROOT)
        shutil.rmtree(path, ignore_errors=True)
    path.parent.mkdir(parents=True, exist_ok=True)
    code, out = sh(["git", "worktree", "add", "--detach", str(path), rev], ROOT)
    if code:
        raise SystemExit(f"worktree for {rev} failed: {out}")
    return path


def java_env(unit: str) -> dict[str, str]:
    version = JDK.get(unit)
    return {"JAVA_HOME": f"/usr/lib/jvm/java-{version}-openjdk-amd64"} if version else {}


def run_test(tree: Path, fix: dict[str, Any]) -> tuple[bool, str]:
    unit = tree / "estate" / fix["unit"]
    kind, selector = fix["test"]["kind"], fix["test"]["select"]
    if kind == "maven":
        cmd = ["mvn", "-B", "-q", "test", f"-Dtest={selector}", "-Dsurefire.failIfNoSpecifiedTests=false"]
    elif kind == "gradle":
        cmd = ["./gradlew", "-q", "--no-daemon", "test", "--tests", selector]
    elif kind == "pytest":
        venv = unit / ".venv" / "bin" / "python"
        if not venv.exists():
            sh(["uv", "venv", "-q", "-p", "3.9", str(unit / ".venv")], unit)
        sh(
            ["uv", "pip", "install", "-q", "-p", str(venv), "-r", "requirements.txt", "-r", "requirements-dev.txt"],
            unit,
        )
        cmd = [str(venv), "-m", "pytest", "-q", selector]
    else:
        raise SystemExit(f"unknown test kind {kind}")
    code, out = sh(cmd, unit, java_env(fix["unit"]))
    return code == 0, out


def unit_suite(tree: Path, unit: str) -> dict[str, Any]:
    code, out = sh(["uv", "run", "python", "scripts/estate.py", unit, "--out", "scan/work/fix-estate"], tree)
    result: dict[str, Any] = {}
    for line in out.splitlines():
        if line.startswith('{"unit"'):
            result = json.loads(line)
    return {
        "passed": code == 0,
        "tests": result.get("tests"),
        "failures": result.get("failures"),
        "runtime": result.get("runtime"),
    }


def rescan(tree: Path, fix: dict[str, Any], scan_id: str) -> dict[str, Any]:
    tools = ROOT / "scan" / "tools"
    for sub in ("bin", ".venv", "spotbugs/lib"):
        target = tree / "scan" / "tools" / sub
        if target.is_symlink() and not target.exists():
            target.unlink()
        if not target.exists() and not target.is_symlink():
            target.parent.mkdir(parents=True, exist_ok=True)
            target.symlink_to(tools / sub)
    code, out = sh(["uv", "run", "python", "-m", "scan.runner", fix["unit"], "--scan-id", scan_id], tree)
    if code:
        return {"ran": False, "error": out[-800:]}
    code, out = sh(["uv", "run", "python", "-m", "scan.scorecard", scan_id, "--out", "scan/work/fix-scorecard"], tree)
    card = json.loads((tree / "scan" / "work" / "fix-scorecard" / f"{scan_id}.json").read_text(encoding="utf-8"))
    still = sorted(set(fix["items"]) & set(card["found_by_any_scanner"]))
    records = json.loads((tree / "scan" / "work" / scan_id / "scans.json").read_text(encoding="utf-8"))["records"]
    return {
        "ran": True,
        "scanners": sorted({f"{r['scanner']} {r['scanner_version']}" for r in records}),
        "items_still_reported": still,
        "clean": not still,
        "found_by_any_scanner": card["found_by_any_scanner"],
    }


def verify(fix: dict[str, Any]) -> dict[str, Any]:
    before = worktree(fix["test_commit"], f"{fix['id']}-before")
    after = worktree(fix["fix_commit"], f"{fix['id']}-after")
    ok_before, out_before = run_test(before, fix)
    ok_after, _ = run_test(after, fix)
    suite = unit_suite(after, fix["unit"])
    scan = rescan(after, fix, f"fix-{fix['id']}")
    result = {
        "id": fix["id"],
        "branch": fix["branch"],
        "items": fix["items"],
        "test": fix["test"],
        "test_commit": fix["test_commit"],
        "fix_commit": fix["fix_commit"],
        "test_failed_before": not ok_before,
        "test_passed_after": ok_after,
        "unit_suite_after": suite,
        "rescan": scan,
        "verified": (not ok_before) and ok_after and suite["passed"] and scan.get("clean", False),
        "verified_at": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "before_output_tail": out_before[-1200:],
    }
    for tree in (before, after):
        sh(["git", "worktree", "remove", "--force", str(tree)], ROOT)
    return result


def main(argv: list[str]) -> int:
    spec = yaml.safe_load((ROOT / "fixes" / "fixes.yaml").read_text(encoding="utf-8"))["fixes"]
    wanted = set(argv) or {f["id"] for f in spec}
    out = ROOT / "evidence" / "fixes"
    out.mkdir(parents=True, exist_ok=True)
    failed = 0
    for fix in spec:
        if fix["id"] not in wanted:
            continue
        result = verify(fix)
        (out / f"{fix['id']}.json").write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
        print(
            f"{fix['id']}: before fails {result['test_failed_before']}, after passes {result['test_passed_after']}, "
            f"unit {result['unit_suite_after']['passed']}, rescan clean {result['rescan'].get('clean')}"
        )
        failed += 0 if result["verified"] else 1
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
