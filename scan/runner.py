"""Run the pinned scanners on one unit or all of them, and write one SARIF file per scanner.

Usage: python -m scan.runner [unit ...] [--scan-id ID] [--only scanner,scanner]

Every scanner must leave SARIF that parses. A scanner that is missing, exits with an
unexpected code, writes nothing, or runs without its database raises ScanFailed, and
the command exits non zero. A scan that did not run is a failure, never a pass.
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
import urllib.request
from dataclasses import asdict
from datetime import UTC, datetime
from pathlib import Path

import yaml

from scan.model import ScanFailed, ScanRecord

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "scan" / "tools"
WORK = ROOT / "scan" / "work"
BIN = TOOLS / "bin"
VENV_BIN = TOOLS / ".venv" / ("Scripts" if os.name == "nt" else "bin")
EXE = ".exe" if os.name == "nt" else ""

JAVA = {"claims-intake": ("maven", "8"), "eligibility-api": ("maven", "17"), "remit-batch": ("gradle", "11")}
SBOMS = ROOT / "evidence" / "sbom"
CYCLONEDX = "org.cyclonedx:cyclonedx-maven-plugin:2.9.3:makeBom"
PLAN: dict[str, list[str]] = {
    "claims-intake": ["sbom", "semgrep:java", "spotbugs", "gitleaks", "osv-scanner", "grype"],
    "eligibility-api": ["sbom", "semgrep:java", "spotbugs", "gitleaks", "osv-scanner", "grype"],
    "remit-batch": ["sbom", "semgrep:java", "spotbugs", "gitleaks", "osv-scanner", "grype"],
    "audit-export": ["sbom", "semgrep:python", "bandit", "gitleaks", "osv-scanner", "grype"],
    "recon-etl": ["sbom", "semgrep:python", "bandit", "gitleaks"],
    "edge-jobs": ["sbom", "semgrep:python", "bandit", "gitleaks", "osv-scanner", "grype"],
    "provider-sync": ["sbom", "psscriptanalyzer", "gitleaks"],
    "member-portal": ["sbom", "semgrep:javascript", "gitleaks", "osv-scanner", "grype"],
    "rules-service": ["sbom", "semgrep:csharp", "gitleaks", "osv-scanner", "grype"],
    "deploy": ["sbom", "semgrep:dockerfile,kubernetes", "gitleaks", "grype:images"],
}


def now() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def tool(name: str) -> str:
    for candidate in (BIN / f"{name}{EXE}", VENV_BIN / f"{name}{EXE}"):
        if candidate.exists():
            return str(candidate)
    found = shutil.which(name)
    if not found:
        raise ScanFailed(f"{name} is not installed: the scan did not run")
    return found


def call(cmd: list[str], *, ok: set[int], cwd: Path = ROOT, env: dict[str, str] | None = None) -> str:
    try:
        proc = subprocess.run(
            cmd, cwd=cwd, capture_output=True, text=True, env={**os.environ, **(env or {})}, check=False, timeout=3600
        )
    except FileNotFoundError as exc:
        raise ScanFailed(f"{cmd[0]} could not start: {exc}") from exc
    if proc.returncode not in ok:
        tail = (proc.stderr or proc.stdout).strip().splitlines()[-5:]
        raise ScanFailed(f"{Path(cmd[0]).name} exited {proc.returncode}: " + " | ".join(tail))
    return proc.stdout + proc.stderr


def go_version(binary: str, module: str) -> str:
    """The module version the binary was built from, as recorded with its go.sum hash."""
    out = call(["go", "version", "-m", binary], ok={0})
    for line in out.splitlines():
        parts = line.split()
        if len(parts) >= 3 and parts[0] in {"mod", "dep"} and parts[1] == module:
            return parts[2]
    raise ScanFailed(f"{binary} does not record a version of {module}")


def java_home(version: str) -> str:
    for key in (f"JAVA_HOME_{version}_X64", f"JAVA_HOME_{version}_x64"):
        if os.environ.get(key):
            return os.environ[key]
    local = Path(f"/usr/lib/jvm/java-{version}-openjdk-amd64")
    if local.exists():
        return str(local)
    raise ScanFailed(f"no JDK {version} to compile the unit for SpotBugs")


# ------------------------------------------------------------------ scanners


def semgrep(unit: str, out: Path, packs: str) -> ScanRecord:
    pins = yaml.safe_load((ROOT / "scan" / "rules.yaml").read_text(encoding="utf-8"))
    configs: list[str] = []
    hashes: list[str] = []
    cache = WORK / "rules"
    cache.mkdir(parents=True, exist_ok=True)
    for pack in packs.split(","):
        pin = pins["packs"][pack]
        path = cache / f"{pack}.yaml"
        if not path.exists() or hashlib.sha256(path.read_bytes()).hexdigest() != pin["sha256"]:
            with urllib.request.urlopen(pin["url"], timeout=120) as r:
                path.write_bytes(r.read())
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if digest != pin["sha256"]:
            raise ScanFailed(f"semgrep pack {pack} changed upstream: {digest} is not the pinned {pin['sha256']}")
        configs += ["--config", str(path)]
        hashes.append(f"{pack} {digest[:12]} read {pin.get('read', pins['read'])}")
    exe = tool("semgrep")
    version = call([exe, "--version"], ok={0}).strip().splitlines()[-1]
    call(
        [
            exe,
            "scan",
            *configs,
            "--sarif",
            "--output",
            str(out),
            "--metrics",
            "off",
            "--disable-version-check",
            "--quiet",
            str(ROOT / "estate" / unit),
        ],
        ok={0},
        env={"SEMGREP_SEND_METRICS": "off"},
    )
    return record(unit, "semgrep", version, "rule packs: " + ", ".join(hashes), out)


def bandit(unit: str, out: Path) -> ScanRecord:
    exe = tool("bandit")
    version = call([exe, "--version"], ok={0}).splitlines()[0].split()[-1]
    call(
        [exe, "-r", str(ROOT / "estate" / unit), "-f", "sarif", "-o", str(out), "-q", "-x", "*/.venv/*,*/tests/*"],
        ok={0, 1},
    )
    return record(unit, "bandit", version, f"rules in bandit {version}", out)


def gitleaks(unit: str, out: Path) -> ScanRecord:
    exe = tool("gitleaks")
    version = go_version(exe, "github.com/zricethezav/gitleaks/v8")
    call(
        [
            exe,
            "dir",
            str(ROOT / "estate" / unit),
            "--report-format",
            "sarif",
            "--report-path",
            str(out),
            "--no-banner",
            "--exit-code",
            "0",
            "--log-level",
            "error",
        ],
        ok={0},
    )
    return record(unit, "gitleaks", version, f"rules in gitleaks {version}", out)


def sbom(unit: str) -> ScanRecord | None:
    """One CycloneDX SBOM per unit. Maven units resolve their own tree; the rest go through Syft."""
    SBOMS.mkdir(parents=True, exist_ok=True)
    target = SBOMS / f"{unit}.cdx.json"
    folder = ROOT / "estate" / unit
    if JAVA.get(unit, ("", ""))[0] == "maven":
        env = {"JAVA_HOME": java_home("17")}
        call(
            ["mvn", "-B", "-q", "-C", CYCLONEDX, "-DincludeTestScope=true", "-DoutputFormat=json", "-DoutputName=bom"],
            ok={0},
            cwd=folder,
            env=env,
        )
        data = json.loads((folder / "target" / "bom.json").read_text(encoding="utf-8"))
        tool_name = f"cyclonedx-maven-plugin {CYCLONEDX.split(':')[2]}"
    else:
        if JAVA.get(unit, ("", ""))[0] == "gradle":
            wrapper = "gradlew.bat" if os.name == "nt" else "./gradlew"
            tree = call(
                [wrapper, "-q", "--no-daemon", "dependencies", "--configuration", "runtimeClasspath"],
                ok={0},
                cwd=folder,
                env={"JAVA_HOME": java_home("11")},
            )
            (SBOMS / f"{unit}.gradle-tree.txt").write_text(tree, encoding="utf-8")
        exe = tool("syft")
        call(
            [
                exe,
                f"dir:{folder}",
                "-o",
                f"cyclonedx-json={target}",
                "-q",
                "--exclude",
                "./**/node_modules/**/test/**",
                "--exclude",
                "./.venv/**",
            ],
            ok={0},
        )
        data = json.loads(target.read_text(encoding="utf-8"))
        tool_name = f"syft {go_version(exe, 'github.com/anchore/syft')}"
    for key in ("serialNumber",):
        data.pop(key, None)
    data.get("metadata", {}).pop("timestamp", None)
    target.write_text(json.dumps(data, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(f"  sbom {unit}: {len(data.get('components', []))} components by {tool_name}", flush=True)
    return None


def osv(unit: str, out: Path) -> ScanRecord:
    exe = tool("osv-scanner")
    version = go_version(exe, "github.com/google/osv-scanner/v2")
    started = now()
    folder = ROOT / "estate" / unit
    if JAVA.get(unit, ("", ""))[0] == "maven":
        work = out.parent / f"{unit}.cdx.json"
        shutil.copyfile(SBOMS / f"{unit}.cdx.json", work)
        source = ["-L", str(work)]
    else:
        source = ["-r", str(folder)]
    call([exe, "scan", "source", *source, "--format", "sarif", "--output", str(out), "--allow-no-lockfiles"], ok={0, 1})
    return record(unit, "osv-scanner", version, f"osv.dev live database queried at {started}", out)


def grype_db(exe: str) -> str:
    call([exe, "db", "update"], ok={0})
    status = _json_tail(call([exe, "db", "status", "-o", "json"], ok={0}))
    built = status.get("built") or status.get("Built") or ""
    valid = str(status.get("valid", status.get("status", ""))).lower()
    if not built or valid in {"false", "invalid", ""}:
        raise ScanFailed(f"grype ran with no usable database: {status}")
    return str(built)


def _json_tail(text: str) -> dict[str, object]:
    start = text.find("{")
    if start < 0:
        raise ScanFailed("grype db status gave no JSON")
    loaded: dict[str, object] = json.loads(text[start:])
    return loaded


def grype(unit: str, out: Path, images: bool = False) -> ScanRecord:
    exe = tool("grype")
    version = go_version(exe, "github.com/anchore/grype")
    built = grype_db(exe)
    if not images:
        maven = JAVA.get(unit, ("", ""))[0] == "maven"
        target = f"sbom:{SBOMS / f'{unit}.cdx.json'}" if maven else f"dir:{ROOT / 'estate' / unit}"
        call([exe, target, "-o", f"sarif={out}", "-q"], ok={0})
        return record(unit, "grype", version, f"grype database built {built}", out)
    refs = []
    for dockerfile in sorted((ROOT / "estate" / unit / "images").glob("*/Dockerfile")):
        m = re.search(r"^FROM\s+(\S+)", dockerfile.read_text(encoding="utf-8"), re.M)
        if m:
            refs.append((dockerfile.parent.name, m.group(1)))
    merged: dict[str, object] | None = None
    for name, ref in refs:
        part = out.with_name(f"grype-{name}.sarif")
        call([exe, f"registry:{ref}", "-o", f"sarif={part}", "-q"], ok={0})
        data = json.loads(part.read_text(encoding="utf-8"))
        for run in data.get("runs", []):
            for res in run.get("results", []):
                for loc in res.get("locations", []):
                    loc.setdefault("physicalLocation", {})["artifactLocation"] = {
                        "uri": str(ROOT / "estate" / unit / "images" / name / "Dockerfile")
                    }
                    loc["physicalLocation"]["region"] = {"startLine": 1}
        if merged is None:
            merged = data
        else:
            runs = merged["runs"]
            assert isinstance(runs, list)
            runs.extend(data.get("runs", []))
    if merged is None:
        raise ScanFailed(f"{unit}: no images to scan")
    out.write_text(json.dumps(merged), encoding="utf-8")
    return record(unit, "grype", version, f"grype database built {built}", out)


def spotbugs(unit: str, out: Path) -> ScanRecord:
    build, jdk = JAVA[unit]
    home = java_home(jdk)
    folder = ROOT / "estate" / unit
    env = {"JAVA_HOME": home}
    if build == "maven":
        call(["mvn", "-B", "-q", "compile"], ok={0}, cwd=folder, env=env)
        cp_file = WORK / f"{unit}.classpath"
        call(
            ["mvn", "-B", "-q", "dependency:build-classpath", f"-Dmdep.outputFile={cp_file}"],
            ok={0},
            cwd=folder,
            env=env,
        )
        aux = cp_file.read_text(encoding="utf-8").strip()
        classes = folder / "target" / "classes"
    else:
        wrapper = "gradlew.bat" if os.name == "nt" else "./gradlew"
        text = call(
            [
                wrapper,
                "-q",
                "--no-daemon",
                "compileJava",
                "--init-script",
                str(TOOLS / "print-classpath.gradle"),
                "keptcurrentClasspath",
            ],
            ok={0},
            cwd=folder,
            env=env,
        )
        aux = os.pathsep.join(line[4:] for line in text.splitlines() if line.startswith("KCP:"))
        classes = folder / "build" / "classes" / "java" / "main"
    lib = TOOLS / "spotbugs" / "lib"
    jars = sorted(lib.glob("*.jar"))
    if not jars:
        raise ScanFailed("SpotBugs jars are missing: run mvn -C dependency:copy-dependencies in scan/tools/spotbugs")
    plugin = next(j for j in jars if j.name.startswith("findsecbugs-plugin"))
    version = (
        next(j.name for j in jars if re.match(r"spotbugs-\d", j.name)).removeprefix("spotbugs-").removesuffix(".jar")
    )
    fsb = plugin.name.removeprefix("findsecbugs-plugin-").removesuffix(".jar")
    runner_java = shutil.which("java") or "java"
    call(
        [
            runner_java,
            "-cp",
            os.pathsep.join(str(j) for j in jars),
            "edu.umd.cs.findbugs.FindBugs2",
            "-effort:max",
            "-low",
            "-pluginList",
            str(plugin),
            "-auxclasspath",
            aux,
            f"-sarif={out}",
            str(classes),
        ],
        ok={0},
    )
    rewrite_spotbugs_paths(out, folder)
    return record(
        unit, "spotbugs", f"{version} with findsecbugs {fsb}", f"rules in spotbugs {version}, findsecbugs {fsb}", out
    )


def rewrite_spotbugs_paths(out: Path, folder: Path) -> None:
    """SpotBugs names classes by package path; point each result at the source file."""
    data = json.loads(out.read_text(encoding="utf-8"))
    src = folder / "src" / "main" / "java"
    for run in data.get("runs", []):
        for res in run.get("results", []):
            for loc in res.get("locations", []):
                art = loc.get("physicalLocation", {}).get("artifactLocation", {})
                uri = art.get("uri", "")
                if uri and not uri.startswith("/") and (src / uri).exists():
                    art["uri"] = str(src / uri)
                    art.pop("uriBaseId", None)
    out.write_text(json.dumps(data), encoding="utf-8")


def psscriptanalyzer(unit: str, out: Path) -> ScanRecord:
    pwsh = tool("pwsh")
    call(
        [
            pwsh,
            "-NoProfile",
            "-File",
            str(TOOLS / "pssa-sarif.ps1"),
            "-Path",
            str(ROOT / "estate" / unit),
            "-OutFile",
            str(out),
        ],
        ok={0},
    )
    version = json.loads(out.read_text(encoding="utf-8-sig"))["runs"][0]["tool"]["driver"]["version"]
    out.write_text(out.read_text(encoding="utf-8-sig"), encoding="utf-8")
    return record(unit, "psscriptanalyzer", version, f"rules in PSScriptAnalyzer {version}", out)


def record(unit: str, scanner: str, version: str, db: str, out: Path) -> ScanRecord:
    if not out.exists() or out.stat().st_size == 0:
        raise ScanFailed(f"{scanner} wrote no SARIF for {unit}")
    try:
        data = json.loads(out.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ScanFailed(f"{scanner} SARIF for {unit} does not parse: {exc}") from exc
    if not data.get("runs"):
        raise ScanFailed(f"{scanner} SARIF for {unit} has no runs")
    results = sum(len(r.get("results", []) or []) for r in data["runs"])
    return ScanRecord(unit, scanner, version, db, out.relative_to(ROOT).as_posix(), results, now())


def run_step(name: str, unit: str, out: Path, arg: str) -> ScanRecord:
    if name == "semgrep":
        return semgrep(unit, out, arg)
    if name == "bandit":
        return bandit(unit, out)
    if name == "gitleaks":
        return gitleaks(unit, out)
    if name == "osv-scanner":
        return osv(unit, out)
    if name == "grype":
        return grype(unit, out, images=arg == "images")
    if name == "spotbugs":
        return spotbugs(unit, out)
    if name == "psscriptanalyzer":
        return psscriptanalyzer(unit, out)
    raise ScanFailed(f"unknown scanner {name}")


def run_unit(unit: str, folder: Path, only: set[str] | None = None) -> list[ScanRecord]:
    if unit not in PLAN:
        raise ScanFailed(f"unknown unit {unit}")
    folder.mkdir(parents=True, exist_ok=True)
    records: list[ScanRecord] = []
    for step in PLAN[unit]:
        name, _, arg = step.partition(":")
        if only and name not in only:
            continue
        out = folder / f"{name}.sarif"
        if name == "sbom":
            print(f"scan {unit} sbom", flush=True)
            sbom(unit)
            continue
        print(f"scan {unit} {name}", flush=True)
        records.append(run_step(name, unit, out, arg))
    return records


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("units", nargs="*")
    parser.add_argument("--scan-id", default=datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ"))
    parser.add_argument("--only", default="")
    args = parser.parse_args(argv)
    units = args.units or list(PLAN)
    only = set(args.only.split(",")) if args.only else None
    base = WORK / args.scan_id
    records: list[ScanRecord] = []
    failed: list[str] = []
    for unit in units:
        try:
            records += run_unit(unit, base / unit, only)
        except ScanFailed as exc:
            failed.append(f"{unit}: {exc}")
            print(f"FAILED {unit}: {exc}", file=sys.stderr, flush=True)
    (base / "scans.json").parent.mkdir(parents=True, exist_ok=True)
    (base / "scans.json").write_text(
        json.dumps({"scan_id": args.scan_id, "records": [asdict(r) for r in records], "failed": failed}, indent=2)
        + "\n",
        encoding="utf-8",
    )
    print(f"{len(records)} scans written under {base.relative_to(ROOT)}; {len(failed)} failed")
    return 1 if failed or not records else 0


if __name__ == "__main__":
    raise SystemExit(main())
