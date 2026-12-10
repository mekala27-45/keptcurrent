"""Read SARIF from any scanner into the one finding shape.

One reader handles every scanner. What differs is how each one states severity, CWE and,
for dependency scanners, the package and version. Those differences are in the small
functions at the bottom, keyed by scanner name.
"""

from __future__ import annotations

import json
import re
from collections.abc import Callable
from pathlib import Path
from typing import Any
from urllib.parse import unquote

from scan.classes import cwe_from, weakness_class
from scan.fingerprint import fingerprint
from scan.model import Finding, ScanFailed

LEVEL = {"error": "high", "warning": "medium", "note": "low", "none": "very low"}
MANIFEST = {
    "claims-intake": "pom.xml",
    "eligibility-api": "pom.xml",
    "remit-batch": "build.gradle",
    "audit-export": "requirements.txt",
    "recon-etl": "requirements.txt",
    "edge-jobs": "requirements.txt",
    "member-portal": "package.json",
    "rules-service": "src/RulesService/RulesService.csproj",
}


def from_score(score: float) -> str:
    if score >= 9.0:
        return "very high"
    if score >= 7.0:
        return "high"
    if score >= 4.0:
        return "medium"
    if score > 0.0:
        return "low"
    return "very low"


def load(path: Path) -> dict[str, Any]:
    if not path.exists():
        raise ScanFailed(f"no SARIF written at {path}")
    try:
        data: dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ScanFailed(f"SARIF at {path} does not parse: {exc}") from exc
    if not data.get("runs"):
        raise ScanFailed(f"SARIF at {path} has no runs")
    return data


def _rules(run: dict[str, Any]) -> dict[str, dict[str, Any]]:
    driver = run.get("tool", {}).get("driver", {})
    rules = list(driver.get("rules", []))
    for ext in run.get("tool", {}).get("extensions", []) or []:
        rules += ext.get("rules", [])
    return {r.get("id", ""): r for r in rules}


def _uri(result: dict[str, Any], run: dict[str, Any]) -> tuple[str, int]:
    locs = result.get("locations") or []
    if not locs:
        return "", 0
    phys = locs[0].get("physicalLocation", {})
    art = phys.get("artifactLocation", {})
    uri = unquote(art.get("uri", ""))
    base = art.get("uriBaseId")
    if base and base in (run.get("originalUriBaseIds") or {}):
        prefix = unquote(run["originalUriBaseIds"][base].get("uri", ""))
        uri = prefix.rstrip("/") + "/" + uri
    uri = re.sub(r"^file://", "", uri)
    line = int(phys.get("region", {}).get("startLine", 0) or 0)
    return uri, line


def _relative(uri: str, scan_root: Path, repo_root: Path) -> str:
    if not uri:
        return ""
    p = Path(uri)
    if not p.is_absolute():
        p = (scan_root / p).resolve()
    try:
        return p.resolve().relative_to(repo_root.resolve()).as_posix()
    except ValueError:
        return uri


def _texts(rule: dict[str, Any], result: dict[str, Any]) -> list[str]:
    props = rule.get("properties", {}) or {}
    texts = [str(t) for t in props.get("tags", [])]
    texts += [str(props.get("cwe", "")), str(result.get("properties", {}).get("cwe", ""))]
    for rel in rule.get("relationships", []) or []:
        texts.append(str(rel.get("target", {}).get("id", "")))
    texts.append(rule.get("helpUri", "") or "")
    texts.append(json.dumps(rule.get("help", {})))
    return texts


def _severity(scanner: str, rule: dict[str, Any], result: dict[str, Any]) -> str:
    props = {**(rule.get("properties", {}) or {}), **(result.get("properties", {}) or {})}
    for key in ("security-severity", "securitySeverity"):
        if props.get(key) not in (None, ""):
            try:
                return from_score(float(props[key]))
            except ValueError:
                pass
    special = SEVERITY.get(scanner)
    if special:
        found = special(rule, result)
        if found:
            return found
    level = result.get("level") or rule.get("defaultConfiguration", {}).get("level") or "warning"
    return LEVEL.get(level, "medium")


def read(
    path: Path,
    *,
    unit: str,
    scanner: str,
    scanner_version: str,
    database_time: str,
    scan_root: Path,
    repo_root: Path,
) -> list[Finding]:
    data = load(path)
    out: list[Finding] = []
    for run in data["runs"]:
        rules = _rules(run)
        for result in run.get("results", []) or []:
            raw_id = result.get("ruleId") or result.get("rule", {}).get("id", "") or "unknown"
            rule = rules.get(raw_id, {})
            rule_id = raw_id.removeprefix("scan.work.rules.")
            uri, line = _uri(result, run)
            file = _relative(uri, scan_root, repo_root)
            message = result.get("message", {}).get("text", "") or ""
            cwe = cwe_from(_texts(rule, result))
            package = version = ""
            advisories: list[str] = []
            parse = DEPENDENCY.get(scanner)
            if parse:
                package, version, advisories = parse(rule_id, rule, message)
                cls = "vulnerable-dependency"
                cwe = "CWE-1395"
                if unit in MANIFEST and not file.startswith(f"estate/{unit}/"):
                    file = f"estate/{unit}/{MANIFEST[unit]}"
            else:
                cls = weakness_class(rule_id, cwe, message if scanner == "psscriptanalyzer" else "")
            source = repo_root / file
            lines = (
                source.read_text(encoding="utf-8", errors="replace").splitlines() if file and source.is_file() else []
            )
            extra = f"{package}@{version}:{','.join(sorted(advisories))}" if parse else ""
            out.append(
                Finding(
                    unit=unit,
                    file=file,
                    line=line,
                    rule=rule_id,
                    weakness_class=cls,
                    cwe=cwe,
                    severity=_severity(scanner, rule, result),
                    scanner=scanner,
                    scanner_version=scanner_version,
                    database_time=database_time,
                    message=message[:500],
                    fingerprint=fingerprint(cls if parse else rule_id, file, [] if parse else lines, line, extra),
                    advisories=advisories,
                    package=package,
                    version=version,
                )
            )
    return out


# ------------------------------------------------------------- per scanner

ADVISORY = re.compile(r"\b(GHSA-[0-9a-z]{4}-[0-9a-z]{4}-[0-9a-z]{4}|CVE-\d{4}-\d{4,}|PYSEC-\d{4}-\d+)\b", re.I)


def _osv(rule_id: str, rule: dict[str, Any], message: str) -> tuple[str, str, list[str]]:
    m = re.search(r"Package '([^']+)@([^']+)'", message)
    pkg, ver = (m.group(1), m.group(2)) if m else ("", "")
    ids = {a.upper() if a.upper().startswith("CVE") else a for a in ADVISORY.findall(rule_id + " " + message)}
    ids |= {a for a in ADVISORY.findall(" ".join(str(x) for x in (rule.get("properties", {}) or {}).get("tags", [])))}
    return pkg, ver, sorted(i if not i.lower().startswith("ghsa") else i.lower().replace("ghsa", "GHSA") for i in ids)


def _grype(rule_id: str, rule: dict[str, Any], message: str) -> tuple[str, str, list[str]]:
    m = re.search(r"package: (\S+), version (\S+?)[ ,]", message)
    pkg, ver = (m.group(1), m.group(2)) if m else ("", "")
    ids = sorted({a for a in ADVISORY.findall(rule_id)})
    return pkg, ver, ids


def _bandit_severity(rule: dict[str, Any], result: dict[str, Any]) -> str:
    sev = str((result.get("properties", {}) or {}).get("issue_severity", "")).lower()
    return {"high": "high", "medium": "medium", "low": "low"}.get(sev, "")


def _pssa_severity(rule: dict[str, Any], result: dict[str, Any]) -> str:
    sev = str((result.get("properties", {}) or {}).get("severity", "")).lower()
    return {"error": "high", "warning": "medium", "information": "low", "parseerror": "high"}.get(sev, "")


def _secret_severity(rule: dict[str, Any], result: dict[str, Any]) -> str:
    return "high"


DEPENDENCY: dict[str, Callable[[str, dict[str, Any], str], tuple[str, str, list[str]]]] = {
    "osv-scanner": _osv,
    "grype": _grype,
}
SEVERITY: dict[str, Callable[[dict[str, Any], dict[str, Any]], str]] = {
    "bandit": _bandit_severity,
    "psscriptanalyzer": _pssa_severity,
    "gitleaks": _secret_severity,
}
