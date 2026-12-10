"""Check one practice item: a drill, or a Java practice finding from the estate.

Usage:
  uv run python practice/check.py PS01            a PowerShell drill
  uv run python practice/check.py PY04            a Python drill
  uv run python practice/check.py SQL07           a SQL drill (needs KC_SQL_CONN)
  uv run python practice/check.py CI-02           a Java practice finding: its test, then a rescan
  uv run python practice/check.py --list          every item and where it lives

Options:
  --solution PATH   check this file instead of the drill's own solution file
  --tree PATH       check a Java finding in another checkout (default: this one)
  --no-rescan       for a Java finding, run its test only

The checker says pass or fail and why. It never prints an answer or an expected value.
Exit code 0 means pass, 1 means fail, 2 means the checker could not run.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

import yaml

PRACTICE = Path(__file__).resolve().parent
ROOT = PRACTICE.parent
GROUPS = {"PS": "powershell", "PY": "python", "SQL": "sql"}
JAVA_UNITS = {"claims-intake": ("8", "maven"), "eligibility-api": ("17", "maven"), "remit-batch": ("11", "gradle")}


class CannotRun(Exception):
    """The checker could not run: a tool or a server is missing. Not a pass and not a fail."""


def drill_folder(item: str) -> Path:
    prefix = re.match(r"[A-Z]+", item)
    group = GROUPS.get(prefix.group(0) if prefix else "")
    if not group:
        raise KeyError(item)
    found = sorted((PRACTICE / group).glob(f"{item}-*"))
    if not found:
        raise KeyError(item)
    return found[0]


def pwsh() -> str:
    exe = shutil.which("pwsh")
    if not exe:
        raise CannotRun("PowerShell 7 (pwsh) is not on the PATH; see practice/SETUP.md")
    return exe


def run(cmd: list[str], cwd: Path, env: dict[str, str] | None = None, timeout: int = 1800) -> tuple[int, str]:
    try:
        proc = subprocess.run(
            cmd,
            cwd=cwd,
            env={**os.environ, **(env or {})},
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
    except FileNotFoundError as exc:
        raise CannotRun(f"{cmd[0]} is not installed") from exc
    return proc.returncode, proc.stdout + proc.stderr


def failures_from_pester(out: str) -> list[str]:
    reasons = []
    for line in out.splitlines():
        line = line.strip()
        if line.startswith("[-]"):
            reasons.append(re.sub(r"\s+\d+(\.\d+)?m?s(\s*\(.*\))?$", "", line[3:].strip()))
    return reasons


def check_powershell(folder: Path, solution: Path) -> tuple[bool, list[str]]:
    custom = folder / "check" / "Check.ps1"
    if custom.exists():
        code, out = run([pwsh(), "-NoProfile", "-File", str(custom), "-Solution", str(solution)], folder)
        reasons = [line[5:] for line in out.splitlines() if line.startswith("FAIL ")]
        return code == 0, reasons or ([] if code == 0 else ["the checker stopped: " + out.strip()[-300:]])
    script = (
        "$ErrorActionPreference = 'Stop'; Import-Module Pester -MinimumVersion 5.5; "
        "$c = New-PesterConfiguration; "
        f"$c.Run.Container = New-PesterContainer -Path '{folder / 'check' / 'Check.Tests.ps1'}' "
        f"-Data @{{ Solution = '{solution}' }}; "
        "$c.Output.Verbosity = 'Detailed'; $c.Output.RenderMode = 'Plaintext'; $c.Run.PassThru = $true; "
        "$r = Invoke-Pester -Configuration $c; "
        "$bad = $r.FailedCount + $r.FailedBlocksCount + $r.FailedContainersCount; "
        "if ($bad -gt 0 -or $r.PassedCount -eq 0) { exit 1 }"
    )
    code, out = run([pwsh(), "-NoProfile", "-Command", script], folder)
    if "Could not find" in out and "Pester" in out:
        raise CannotRun("Pester 5.5 or later is not installed; see practice/SETUP.md")
    return code == 0, failures_from_pester(out) if code else []


def check_python(folder: Path, solution: Path) -> tuple[bool, list[str]]:
    custom = folder / "check" / "check.py"
    if custom.exists():
        code, out = run([sys.executable, str(custom), str(solution)], folder)
        reasons = [line[5:] for line in out.splitlines() if line.startswith("FAIL ")]
        return code == 0, reasons
    cmd = [
        sys.executable,
        "-m",
        "pytest",
        "-q",
        "-p",
        "no:cacheprovider",
        "-o",
        "addopts=",
        "--tb=line",
        "--import-mode=importlib",
        "--rootdir",
        str(PRACTICE / "python"),
        str(folder / "check"),
    ]
    code, out = run(cmd, ROOT, {"KC_SOLUTION": str(solution)})
    reasons = []
    for line in out.splitlines():
        if line.startswith("FAILED") or line.startswith("ERROR"):
            name = line.split("::")[-1].split(" - ")[0].removeprefix("test_").replace("_", " ")
            reasons.append(name + (" (the function is not written yet)" if "not done yet" in line else ""))
    return code == 0, reasons


def sql_text(path: Path) -> str:
    return "\n".join(
        line for line in path.read_text(encoding="utf-8").splitlines() if not line.strip().startswith("--")
    )


def hash_rows(rows: list[tuple[Any, ...]], ordered: bool) -> str:
    lines = ["|".join(str(v) for v in r) for r in rows]
    if not ordered:
        lines.sort()
    return hashlib.sha256("\n".join(lines).encode()).hexdigest()


def run_batch(cur: Any, sql: str) -> tuple[list[tuple[Any, ...]], list[str]]:
    from ops.sqltools import measure

    cur.execute(sql)
    rows, plans, _ = measure.drain(cur)
    return rows, plans


def check_sql(folder: Path, solution: Path) -> tuple[bool, list[str]]:
    if not os.environ.get("KC_SQL_CONN"):
        raise CannotRun("set KC_SQL_CONN to the lab server; see ops/sql/README.md")
    sys.path.insert(0, str(ROOT))
    from ops.sqltools import measure

    spec = yaml.safe_load((folder / "expected.yaml").read_text(encoding="utf-8"))
    answer = sql_text(solution)
    reasons: list[str] = []
    for word in spec.get("forbid", []):
        if re.search(rf"\b{word}\b", answer, re.I):
            reasons.append(f"the answer uses {word}, which this drill rules out")
    if "not done yet" in answer:
        return False, ["the answer is not written yet"]
    conn = measure.connect()
    cur = conn.cursor()
    try:
        cur.execute("BEGIN TRANSACTION")
        if (folder / "setup.sql").exists():
            for batch in measure.batches(folder / "setup.sql"):
                run_batch(cur, batch)
        if spec.get("plan_includes"):
            cur.execute("SET STATISTICS XML ON")
        try:
            rows, plans = run_batch(cur, answer)
        except Exception as exc:  # the server's own message is the useful reason
            return False, [f"the server refused the answer: {str(exc).split('](')[0][-240:]}"]
        if spec.get("plan_includes"):
            cur.execute("SET STATISTICS XML OFF")
            ops = sorted({op for p in plans for op in measure.operators(p)})
            if spec["plan_includes"] not in ops:
                reasons.append(f"the plan has no {spec['plan_includes']}; it used {', '.join(ops) or 'no operator'}")
        if (folder / "check.sql").exists():
            rows, _ = run_batch(cur, sql_text(folder / "check.sql"))
            ok, detail = rows[0] if rows else (0, "the check returned nothing")
            if not ok:
                reasons.append(str(detail))
        else:
            if len(rows) != spec["expected_rows"]:
                reasons.append(f"the result has {len(rows)} rows; the expected result has {spec['expected_rows']}")
            elif hash_rows(rows, spec.get("ordered", False)) != spec["expected_sha256"]:
                what = "values or order" if spec.get("ordered") else "values"
                reasons.append(f"the row count is right but the {what} differ from the expected result")
    finally:
        cur.execute("IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION")
        conn.close()
    return not reasons, reasons


def inventory() -> dict[str, dict[str, Any]]:
    data = yaml.safe_load((ROOT / "inventory" / "planted.yaml").read_text(encoding="utf-8"))
    items = data["items"] if isinstance(data, dict) else data
    return {i["id"]: i for i in items}


def java_findings() -> dict[str, dict[str, Any]]:
    return {
        k: v for k, v in inventory().items() if v["kind"] == "practice" and v["unit"] in JAVA_UNITS and v.get("check")
    }


def java_home(version: str) -> str:
    for key in (f"JAVA_HOME_{version}_X64", f"JAVA_HOME_{version}_x64"):
        if os.environ.get(key):
            return os.environ[key]
    local = Path(f"/usr/lib/jvm/java-{version}-openjdk-amd64")
    if local.exists():
        return str(local)
    raise CannotRun(f"no JDK {version}: install it and set JAVA_HOME_{version}_X64; see practice/SETUP.md")


def check_java(item: dict[str, Any], tree: Path, rescan: bool) -> tuple[bool, list[str]]:
    unit = tree / "estate" / item["unit"]
    jdk, build = JAVA_UNITS[item["unit"]]
    env = {"JAVA_HOME": java_home(jdk)}
    check = item["check"]
    if build == "maven":
        test = next((unit / "src" / "test").rglob("*PracticeTest.java")).stem
        cmd = [
            "mvn",
            "-B",
            "-q",
            "test",
            "-Dpractice",
            f"-Dtest={test}#{check}_*",
            "-Dsurefire.failIfNoSpecifiedTests=false",
        ]
        if os.name == "nt":
            cmd[0] = "mvn.cmd"
    else:
        cmd = [
            "gradlew.bat" if os.name == "nt" else "./gradlew",
            "-q",
            "--no-daemon",
            "test",
            "-Ppractice",
            "--tests",
            f"*{check}_*",
        ]
    code, out = run(cmd, unit, env)
    reasons: list[str] = []
    if code != 0:
        if "COMPILATION ERROR" in out or "Compilation failed" in out or "compileJava FAILED" in out:
            reasons.append("the unit does not compile")
        else:
            reasons.append(f"the practice check {check} still fails")
    if rescan and not reasons:
        reasons += rescan_unit(item, tree)
    return not reasons, reasons


def rescan_unit(item: dict[str, Any], tree: Path) -> list[str]:
    tools = ROOT / "scan" / "tools"
    if not (tools / "bin").exists():
        raise CannotRun("the scanners are not installed; run scan/tools/install.sh first")
    if tree != ROOT:
        for sub in ("bin", ".venv", "spotbugs/lib"):
            target = tree / "scan" / "tools" / sub
            if target.is_symlink() and not target.exists():
                target.unlink()
            if not target.exists() and not target.is_symlink():
                target.parent.mkdir(parents=True, exist_ok=True)
                target.symlink_to(tools / sub)
    scan_id = f"practice-{item['id'].lower()}"
    code, out = run([sys.executable, "-m", "scan.runner", item["unit"], "--scan-id", scan_id], tree)
    if code:
        raise CannotRun(
            "the rescan did not run, which counts as a failure of the scan, not of your fix:\n" + out[-600:]
        )
    out_dir = Path(tempfile.mkdtemp(prefix="kc-practice-"))
    code, out = run([sys.executable, "-m", "scan.scorecard", scan_id, "--out", str(out_dir)], tree)
    if code:
        raise CannotRun("the scorecard did not run:\n" + out[-600:])
    card = json.loads((out_dir / f"{scan_id}.json").read_text(encoding="utf-8"))
    if item["id"] in card["found_by_any_scanner"]:
        return [f"the rescan still reports {item['id']} ({item['class']}) in {Path(item['file']).name}"]
    return []


def listing() -> int:
    for group, name in GROUPS.items():
        for folder in sorted((PRACTICE / name).glob(f"{group}[0-9]*")):
            print(f"{folder.name.split('-')[0]:<8} {folder.relative_to(ROOT)}")
    for k, v in sorted(java_findings().items()):
        print(f"{k:<8} {v['file']} ({v['class']})")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("item", nargs="?")
    parser.add_argument("--solution", type=Path)
    parser.add_argument("--tree", type=Path, default=ROOT)
    parser.add_argument("--no-rescan", action="store_true")
    parser.add_argument("--list", action="store_true")
    args = parser.parse_args(argv)
    if args.list or not args.item:
        return listing()
    item = args.item.upper()
    try:
        if item in java_findings():
            ok, reasons = check_java(java_findings()[item], args.tree.resolve(), not args.no_rescan)
        else:
            folder = drill_folder(item)
            group = folder.parent.name
            default = {"powershell": "Solution.ps1", "python": "solution.py", "sql": "solution.sql"}[group]
            if item in ("PS07", "PY07"):
                default = "Solution.Tests.ps1" if group == "powershell" else "test_solution.py"
            solution = (args.solution or folder / default).resolve()
            if not solution.exists():
                print(f"FAIL no answer file at {solution}")
                return 1
            ok, reasons = {"powershell": check_powershell, "python": check_python, "sql": check_sql}[group](
                folder, solution
            )
    except KeyError:
        print(f"no practice item named {args.item}; run with --list")
        return 2
    except CannotRun as exc:
        print(f"CANNOT RUN {exc}")
        return 2
    if ok:
        print(f"PASS {item}")
        return 0
    print(f"FAIL {item}")
    for reason in reasons or ["the checks did not pass"]:
        print(f"  {reason}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
