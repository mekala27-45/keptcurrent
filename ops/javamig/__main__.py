"""Move a copy of claims-intake to Spring Boot 4 with OpenRewrite and measure it.

    python -m ops.javamig --out work/javamig

Steps, each on a fresh copy under --out:
  1. before: the unit as it is on main, tests and practice checks on JDK 8
  2. recipe: the OpenRewrite recipe alone, then the tests (they are expected to fail)
  3. after:  the recipe plus the hand fixes in hand-fixes.patch, tests on each JDK
     in the plan and the practice checks
Dependency versions are listed for both sides. Nothing is written back to estate/.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[2]
MVN = ["mvn", "-B", "-C", "--no-transfer-progress"]


def java_home(version: str) -> str:
    for key in (f"JAVA_HOME_{version}_X64", f"JAVA_HOME_{version}_x64"):
        if os.environ.get(key):
            return os.environ[key]
    local = Path(f"/usr/lib/jvm/java-{version}-openjdk-amd64")
    if local.exists():
        return str(local)
    raise SystemExit(f"no JDK {version}")


def mvn(args: list[str], cwd: Path, jdk: str, log: Path) -> int:
    env = {**os.environ, "JAVA_HOME": java_home(jdk)}
    env["PATH"] = f"{env['JAVA_HOME']}/bin{os.pathsep}{env['PATH']}"
    with log.open("w", encoding="utf-8") as fh:
        proc = subprocess.run([*MVN, *args], cwd=cwd, env=env, stdout=fh, stderr=subprocess.STDOUT, check=False)
    return proc.returncode


def copy_unit(src: Path, dest: Path) -> Path:
    if dest.exists():
        shutil.rmtree(dest)
    shutil.copytree(src, dest, ignore=shutil.ignore_patterns("target", ".idea"))
    return dest


def git(args: list[str], cwd: Path) -> str:
    out = subprocess.run(
        ["git", "-c", "user.name=lab", "-c", "user.email=lab@localhost", *args],
        cwd=cwd, capture_output=True, text=True, check=True,
    )
    return out.stdout


def surefire(folder: Path) -> dict[str, Any]:
    total = failures = errors = skipped = 0
    failed: list[str] = []
    passed: list[str] = []
    for report in sorted((folder / "target" / "surefire-reports").glob("TEST-*.xml")):
        suite = ET.parse(report).getroot()
        total += int(suite.get("tests", 0))
        failures += int(suite.get("failures", 0))
        errors += int(suite.get("errors", 0))
        skipped += int(suite.get("skipped", 0))
        for case in suite.iter("testcase"):
            name = f"{case.get('classname', '').rsplit('.', 1)[-1]}.{case.get('name')}"
            if case.find("failure") is not None or case.find("error") is not None:
                failed.append(name)
            elif case.find("skipped") is None:
                passed.append(name)
    return {"tests": total, "failures": failures, "errors": errors, "skipped": skipped,
            "passed": sorted(passed), "failed": sorted(failed)}


def causes(log: Path, limit: int = 6) -> list[str]:
    seen: list[str] = []
    for line in log.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith("Caused by: "):
            text = line[len("Caused by: "):][:200]
            if text not in seen:
                seen.append(text)
    return seen[-limit:]


DEP_LINE = re.compile(r"^\s*([\w.\-]+):([\w.\-]+):jar:([\w.\-]+):(\w+)")


def dependencies(folder: Path, jdk: str, watch: list[str], logs: Path, label: str) -> dict[str, str]:
    out = folder / "target" / "deps.txt"
    out.parent.mkdir(parents=True, exist_ok=True)
    goal = ["dependency:list", f"-DoutputFile={out}", "-DincludeScope=test"]
    code = mvn(goal, folder, jdk, logs / f"deps-{label}.log")
    if code != 0 or not out.exists():
        return {}
    found: dict[str, str] = {}
    for line in out.read_text(encoding="utf-8").splitlines():
        m = DEP_LINE.match(line)
        if m and f"{m.group(1)}:{m.group(2)}" in watch:
            found[f"{m.group(1)}:{m.group(2)}"] = m.group(3)
    return found


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="ops.javamig")
    ap.add_argument("--plan", type=Path, default=ROOT / "ops" / "javamig" / "plan.yaml")
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args(argv)
    plan = yaml.safe_load(args.plan.read_text(encoding="utf-8"))
    out: Path = args.out.resolve()
    logs = out / "logs"
    logs.mkdir(parents=True, exist_ok=True)
    unit = ROOT / "estate" / plan["unit"]
    result: dict[str, Any] = {"unit": plan["unit"], "recipe": plan["recipe"], "plugin": plan["plugin"],
                              "recipes": plan["recipes"]}

    # 1. before
    before = copy_unit(unit, out / "before")
    jdk_b = plan["jdk_before"]
    result["before"] = {
        "jdk": jdk_b,
        "exit": mvn(["test"], before, jdk_b, logs / "before-test.log"),
        "tests": surefire(before),
    }
    shutil.rmtree(before / "target" / "surefire-reports", ignore_errors=True)
    result["before"]["practice_exit"] = mvn(["test", "-Dpractice"], before, jdk_b, logs / "before-practice.log")
    result["before"]["practice"] = surefire(before)
    result["before"]["dependencies"] = dependencies(before, jdk_b, plan["watch"], logs, "before")

    # 2. recipe alone
    after = copy_unit(unit, out / "after")
    (after / ".gitignore").write_text("target/\n", encoding="utf-8")
    git(["init", "-q"], after)
    git(["add", "-A"], after)
    git(["commit", "-q", "-m", "before"], after)
    rewrite = [
        f"{plan['plugin']}:run",
        f"-Drewrite.recipeArtifactCoordinates={plan['recipes']}",
        f"-Drewrite.activeRecipes={plan['recipe']}",
    ]
    jdk_r = plan["jdk_run"]
    code = mvn(rewrite, after, jdk_r, logs / "recipe.log")
    if code != 0:
        result["recipe_exit"] = code
        (out / "summary.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        print(f"the recipe did not run (exit {code}); see {logs / 'recipe.log'}")
        return 1
    git(["add", "-A"], after)
    stat = git(["diff", "--cached", "--stat"], after)
    (out / "recipe.diff").write_text(git(["diff", "--cached"], after), encoding="utf-8")
    git(["commit", "-q", "-m", "recipe"], after)
    result["recipe_changed"] = [line.split("|")[0].strip() for line in stat.splitlines() if "|" in line]
    shutil.rmtree(after / "target", ignore_errors=True)
    result["recipe_only"] = {
        "jdk": jdk_r,
        "exit": mvn(["test"], after, jdk_r, logs / "recipe-test.log"),
        "tests": surefire(after),
        "causes": causes(logs / "recipe-test.log"),
    }

    # 3. after: recipe plus hand fixes
    patch = ROOT / plan["hand_fixes"]
    git(["apply", "--index", str(patch)], after)
    result["hand_fixed"] = [line.split("|")[0].strip()
                            for line in git(["diff", "--cached", "--stat"], after).splitlines() if "|" in line]
    git(["commit", "-q", "-m", "hand fixes"], after)
    runs = []
    for jdk in plan["jdk_after"]:
        shutil.rmtree(after / "target", ignore_errors=True)
        code = mvn(["test"], after, jdk, logs / f"after-test-{jdk}.log")
        runs.append({"jdk": jdk, "exit": code, "tests": surefire(after)})
    result["after"] = {"runs": runs}
    shutil.rmtree(after / "target" / "surefire-reports", ignore_errors=True)
    result["after"]["practice_exit"] = mvn(["test", "-Dpractice"], after, jdk_r, logs / "after-practice.log")
    result["after"]["practice"] = surefire(after)
    result["after"]["dependencies"] = dependencies(after, jdk_r, plan["watch"], logs, "after")

    bp = set(result["before"]["practice"]["passed"])
    ap_ = set(result["after"]["practice"]["passed"])
    result["practice_now_passing"] = sorted(ap_ - bp)
    result["practice_now_failing"] = sorted(bp - ap_)
    (out / "summary.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    lines = summary_lines(result)
    (out / "lines.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    ok = result["before"]["exit"] == 0 and all(r["exit"] == 0 for r in runs)
    return 0 if ok else 1


def counts(t: dict[str, Any]) -> str:
    return f"{t['tests']} tests, {t['failures']} failures, {t['errors']} errors, {t['skipped']} skipped"


def summary_lines(r: dict[str, Any]) -> list[str]:
    lines = [
        f"recipe {r['recipe']} from {r['recipes']} by {r['plugin']}",
        f"before, JDK {r['before']['jdk']}: exit {r['before']['exit']}, {counts(r['before']['tests'])}",
        f"recipe changed: {', '.join(r.get('recipe_changed', []))}",
        f"recipe only, JDK {r['recipe_only']['jdk']}: exit {r['recipe_only']['exit']}, "
        f"{counts(r['recipe_only']['tests'])}",
    ]
    lines += [f"  cause: {c}" for c in r["recipe_only"]["causes"]]
    lines.append(f"hand fixes: {', '.join(r.get('hand_fixed', []))}")
    for run in r["after"]["runs"]:
        lines.append(f"after, JDK {run['jdk']}: exit {run['exit']}, {counts(run['tests'])}")
    bp, ap_ = r["before"]["practice"], r["after"]["practice"]
    lines.append(f"practice checks before: {len(bp['passed'])} pass, {len(bp['failed'])} fail")
    lines.append(f"practice checks after: {len(ap_['passed'])} pass, {len(ap_['failed'])} fail")
    lines.append(f"practice checks the move alone turns green: {r['practice_now_passing']}")
    lines.append(f"practice checks the move turns red: {r['practice_now_failing']}")
    names = sorted(set(r["before"]["dependencies"]) | set(r["after"]["dependencies"]))
    for name in names:
        old, new = r["before"]["dependencies"].get(name, "-"), r["after"]["dependencies"].get(name, "-")
        lines.append(f"  {name}: {old} -> {new}")
    return lines


if __name__ == "__main__":
    sys.exit(main())
