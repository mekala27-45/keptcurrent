"""Build and test one estate unit at its stated runtime, and write the result as evidence.

Usage: python scripts/estate.py <unit> [--practice] [--out evidence/estate]

Every unit reports through a JUnit or TRX file, so the counts come from the test
runner, not from parsing console text. --practice runs the practice checks instead,
which are expected to fail on main.
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ESTATE = ROOT / "estate"


@dataclass
class UnitRun:
    unit: str
    suite: str
    runtime: str
    command: str
    tests: int
    failures: int
    exit_code: int
    finished: str
    host: str


def java_home(version: str) -> str:
    for key in (f"JAVA_HOME_{version}_X64", f"JAVA_HOME_{version}_x64"):
        if os.environ.get(key):
            return os.environ[key]
    local = Path(f"/usr/lib/jvm/java-{version}-openjdk-amd64")
    if local.exists():
        return str(local)
    raise SystemExit(f"no JDK {version} found: set JAVA_HOME_{version}_X64")


def run(cmd: list[str], cwd: Path, env: dict[str, str] | None = None) -> int:
    print("$ " + " ".join(cmd), flush=True)
    return subprocess.run(cmd, cwd=cwd, env={**os.environ, **(env or {})}, check=False).returncode


def capture(cmd: list[str], env: dict[str, str] | None = None) -> str:
    out = subprocess.run(cmd, capture_output=True, text=True, env={**os.environ, **(env or {})}, check=False)
    text = (out.stdout + out.stderr).strip().splitlines()
    lines = [line for line in text if "Picked up" not in line]
    return lines[0] if lines else "unknown"


def junit_counts(files: list[Path]) -> tuple[int, int]:
    """Count test cases directly, so runners that leave suite totals out (node) count the same way."""
    tests = failures = 0
    for f in files:
        for case in ET.parse(f).getroot().iter("testcase"):
            tests += 1
            if case.find("failure") is not None or case.find("error") is not None:
                failures += 1
    return tests, failures


def trx_counts(files: list[Path]) -> tuple[int, int]:
    tests = failures = 0
    for f in files:
        root = ET.parse(f).getroot()
        for c in root.iter():
            if c.tag.endswith("Counters"):
                tests += int(c.get("total", 0))
                failures += int(c.get("failed", 0)) + int(c.get("error", 0))
    return tests, failures


def maven(unit: Path, jdk: str, practice: bool) -> tuple[str, str, int, tuple[int, int]]:
    home = java_home(jdk)
    env = {"JAVA_HOME": home}
    shutil.rmtree(unit / "target" / "surefire-reports", ignore_errors=True)
    cmd = ["mvn", "-B", "-q", "test"] + (["-Dpractice"] if practice else [])
    code = run(cmd, unit, env)
    counts = junit_counts(sorted((unit / "target" / "surefire-reports").glob("TEST-*.xml")))
    return capture([f"{home}/bin/java", "-version"], env), " ".join(cmd), code, counts


def gradle(unit: Path, jdk: str, practice: bool) -> tuple[str, str, int, tuple[int, int]]:
    home = java_home(jdk)
    env = {"JAVA_HOME": home}
    shutil.rmtree(unit / "build" / "test-results", ignore_errors=True)
    wrapper = "gradlew.bat" if os.name == "nt" else "./gradlew"
    cmd = [wrapper, "test", "-q", "--no-daemon"] + (["-Ppractice"] if practice else [])
    code = run(cmd, unit, env)
    counts = junit_counts(sorted((unit / "build" / "test-results" / "test").glob("*.xml")))
    return capture([f"{home}/bin/java", "-version"], env), " ".join(cmd), code, counts


def python39(unit: Path, practice: bool) -> tuple[str, str, int, tuple[int, int]]:
    venv = unit / ".venv"
    py = venv / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    if not py.exists():
        run(["uv", "venv", "-q", "-p", "3.9", str(venv)], unit)
    reqs = ["-r", "requirements-dev.txt"]
    if unit.name == "audit-export":
        reqs += ["-r", "requirements.txt"]
    run(["uv", "pip", "install", "-q", "-p", str(py), *reqs], unit)
    report = unit / ".venv" / "junit.xml"
    marker = ["-m", "practice", "-o", "addopts=-q"] if practice else []
    cmd = [str(py), "-m", "pytest", f"--junitxml={report}", *marker]
    code = run(cmd, unit)
    return (
        capture([str(py), "--version"]),
        "pytest" + (" -m practice" if practice else ""),
        code,
        junit_counts([report]),
    )


def pester(unit: Path, practice: bool) -> tuple[str, str, int, tuple[int, int]]:
    report = unit / "tests" / "pester-results.xml"
    path = "tests/practice" if practice else "tests"
    tag = "$c.Filter.Tag = 'Practice'" if practice else "$c.Filter.ExcludeTag = 'Practice'"
    script = (
        "Import-Module Pester -MinimumVersion 5.5; $c = New-PesterConfiguration; "
        f"$c.Run.Path = '{path}'; {tag}; $c.Run.Exit = $true; $c.Output.Verbosity = 'Normal'; "
        "$c.TestResult.Enabled = $true; $c.TestResult.OutputFormat = 'JUnitXml'; "
        f"$c.TestResult.OutputPath = '{report}'; "
        "Invoke-Pester -Configuration $c"
    )
    code = run(["pwsh", "-NoProfile", "-Command", script], unit)
    version = capture(["pwsh", "-NoProfile", "-Command", "$PSVersionTable.PSVersion.ToString()"])
    return "PowerShell " + version, f"Invoke-Pester {path}", code, junit_counts([report])


def node(unit: Path, practice: bool) -> tuple[str, str, int, tuple[int, int]]:
    npm = "npm.cmd" if os.name == "nt" else "npm"
    run([npm, "ci", "--no-audit", "--no-fund"], unit)
    report = unit / "node-junit.xml"
    pattern = "test/practice/*.test.js" if practice else "test/*.test.js"
    cmd = ["node", "--test", "--test-reporter=junit", f"--test-reporter-destination={report}", pattern]
    code = run(cmd, unit)
    if not practice and code == 0:
        code = run([npm, "run", "build"], unit)
    return capture(["node", "--version"]), " ".join([*cmd[:2], pattern]), code, junit_counts([report])


def dotnet(unit: Path, practice: bool) -> tuple[str, str, int, tuple[int, int]]:
    results = unit / "tests" / "TestResults"
    shutil.rmtree(results, ignore_errors=True)
    flt = "Category=Practice" if practice else "Category!=Practice"
    cmd = [
        "dotnet",
        "test",
        "tests/RulesService.Tests",
        "--filter",
        flt,
        "--logger",
        "trx",
        "--results-directory",
        str(results),
    ]
    code = run(cmd, unit, {"DOTNET_CLI_TELEMETRY_OPTOUT": "1", "DOTNET_NOLOGO": "1"})
    return (
        "dotnet " + capture(["dotnet", "--version"]),
        " ".join(cmd[:5]),
        code,
        trx_counts(sorted(results.glob("*.trx"))),
    )


def deploy(unit: Path, practice: bool) -> tuple[str, str, int, tuple[int, int]]:
    report = unit / "junit.xml"
    cmd = [sys.executable, "-m", "pytest", "-q", str(unit / "tests"), f"--junitxml={report}"]
    code = run(cmd, ROOT)
    return "Python " + platform.python_version(), "pytest estate/deploy/tests", code, junit_counts([report])


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("unit")
    parser.add_argument("--practice", action="store_true")
    parser.add_argument("--out", default="evidence/estate")
    parser.add_argument("--expect-all-fail", action="store_true", help="practice on main: every check must fail")
    args = parser.parse_args()
    unit = ESTATE / args.unit
    builders = {
        "claims-intake": lambda: maven(unit, "8", args.practice),
        "eligibility-api": lambda: maven(unit, "17", args.practice),
        "remit-batch": lambda: gradle(unit, "11", args.practice),
        "audit-export": lambda: python39(unit, args.practice),
        "recon-etl": lambda: python39(unit, args.practice),
        "edge-jobs": lambda: python39(unit, args.practice),
        "provider-sync": lambda: pester(unit, args.practice),
        "member-portal": lambda: node(unit, args.practice),
        "rules-service": lambda: dotnet(unit, args.practice),
        "deploy": lambda: deploy(unit, args.practice),
    }
    if args.unit not in builders:
        raise SystemExit(f"unknown unit {args.unit}")
    runtime, command, code, (tests, failures) = builders[args.unit]()
    result = UnitRun(
        unit=args.unit,
        suite="practice" if args.practice else "unit",
        runtime=runtime,
        command=command,
        tests=tests,
        failures=failures,
        exit_code=code,
        finished=datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        host=f"{platform.system()} {platform.release()}",
    )
    out = ROOT / args.out
    out.mkdir(parents=True, exist_ok=True)
    name = f"{args.unit}{'-practice' if args.practice else ''}.json"
    (out / name).write_text(json.dumps(asdict(result), indent=2) + "\n", encoding="utf-8")
    print(json.dumps(asdict(result)))
    if tests == 0:
        print("no tests ran: that is a failure", file=sys.stderr)
        return 1
    if args.practice:
        if args.expect_all_fail and failures != tests:
            print(f"{tests - failures} practice checks pass on main: a check is not live", file=sys.stderr)
            return 1
        return 0
    return 1 if code != 0 or failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
