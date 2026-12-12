"""Check one owner lab from the evidence file you recorded on your own computer.

Usage:
  uv run python owner-labs/check.py integration-services
  uv run python owner-labs/check.py access
  uv run python owner-labs/check.py kafka-pyspark
  uv run python owner-labs/check.py bitbucket

Options:
  --evidence PATH   read this file or folder instead of the one under evidence/owner-labs

It says PASS or FAIL for each check and why. It never prints an answer or an expected value.
Exit code 0 means pass, 1 means fail, 2 means there is no evidence to check yet.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
EVIDENCE = ROOT / "evidence" / "owner-labs"
Result = list[tuple[str, bool, str]]


class NoEvidence(Exception):
    """Nothing recorded yet. Not a pass and not a fail."""


def read_json(path: Path) -> Any:
    if not path.is_file():
        raise NoEvidence(f"{path.relative_to(ROOT) if path.is_relative_to(ROOT) else path} does not exist yet")
    return json.loads(path.read_text(encoding="utf-8-sig"))


# ---------------------------------------------------------------- integration services

CAUSE_WORDS = {
    "renamed": re.compile(r"column|header|field", re.I),
    "toolong": re.compile(r"trunc|too long|length|does not fit|doesn't fit|width|size", re.I),
    "badtype": re.compile(r"conver|type|numeric|decimal|cast|number", re.I),
}


def source_claims() -> tuple[int, int]:
    with (HERE / "integration-services" / "data" / "claims.csv").open(encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    return len(rows), len({r["claim_id"] for r in rows})


def check_integration_services(path: Path) -> Result:
    runs = read_json(path).get("runs") or []
    rows, distinct = source_claims()
    out: Result = []

    def last(case: str) -> dict[str, Any] | None:
        found = [r for r in runs if r.get("case") == case]
        return found[-1] if found else None

    good = last("good")
    if good is None:
        out.append(("file to staging", False, "no run recorded with -Case good"))
    elif good.get("exit_code") != 0:
        out.append(("file to staging", False, "the good load did not end with exit code 0"))
    elif good.get("stage_rows") != rows:
        out.append(("file to staging", False, "the staging table does not hold one row per line of claims.csv"))
    else:
        out.append(("file to staging", True, "exit code 0 and every row staged"))

    merges = [r for r in runs if r.get("case") == "merge"]
    if len(merges) < 2:
        out.append(("merge", False, "record the merge twice, so the second run shows it can repeat"))
    elif any(r.get("exit_code") != 0 for r in merges[-2:]):
        out.append(("merge", False, "one of the last two merges did not end with exit code 0"))
    elif any(r.get("target_rows") != distinct for r in merges[-2:]):
        out.append(("merge", False, "the target does not hold exactly one row per claim after each merge"))
    else:
        out.append(("merge", True, "two runs, exit code 0, one row per claim each time"))

    for case, pattern in CAUSE_WORDS.items():
        run = last(case)
        name = f"break: {case}"
        if run is None:
            out.append((name, False, f"no run recorded with -Case {case}"))
        elif run.get("exit_code") == 0:
            out.append((name, False, "the run ended with exit code 0; the break should make the package fail"))
        elif not run.get("error_lines"):
            out.append((name, False, "no error lines were kept from dtexec"))
        elif len(str(run.get("cause", "")).split()) < 6:
            out.append((name, False, "write the cause as a sentence of your own, at least six words"))
        elif not pattern.search(str(run.get("cause", ""))):
            out.append((name, False, "the cause does not say what kind of problem it is"))
        else:
            out.append((name, True, "failed as it should, with the messages and a cause"))
    return out


# ---------------------------------------------------------------- access


def function_body(text: str, name: str) -> str:
    m = re.search(rf"^\s*(?:Public |Private )?Function {name}\b.*?^\s*End Function", text, re.S | re.M | re.I)
    return m.group(0) if m else ""


def handler_part(body: str) -> str:
    """The part of a function from its error handler label to the end."""
    m = re.search(r"On Error GoTo (\w+)", body, re.I)
    if not m:
        return ""
    label = re.search(rf"^\s*{m.group(1)}:\s*$", body, re.M)
    return body[label.start() :] if label else ""


def runs_of(text: str) -> dict[str, list[str]]:
    lines = [ln.rstrip("\r").split("\t") for ln in text.splitlines() if ln.strip()]
    return {parts[0]: parts[1:] for parts in lines}


def check_access(folder: Path) -> Result:
    module_file, refs_file, runs_file = folder / "ClaimTools.bas", folder / "references.txt", folder / "runs.txt"
    if not module_file.is_file():
        raise NoEvidence("no ClaimTools.bas under evidence/owner-labs/access yet: run RecordAccessEvidence")
    text = module_file.read_text(encoding="utf-8-sig", errors="replace")
    code = "\n".join(ln for ln in text.splitlines() if not ln.lstrip().startswith("'"))
    refs = refs_file.read_text(encoding="utf-8-sig", errors="replace") if refs_file.is_file() else ""
    runs = runs_of(runs_file.read_text(encoding="utf-8-sig", errors="replace")) if runs_file.is_file() else {}
    mark, export = function_body(code, "MarkPaid"), function_body(code, "ExportPended")
    out: Result = []
    if not mark or not export:
        return [("module", False, "MarkPaid and ExportPended must keep their names")]

    early_bound = re.search(r"\bAs\s+(New\s+)?Scripting\.", code, re.I) or re.search(r"New\s+Scripting\.", code, re.I)
    has_ref = re.search(r"^Scripting\t.*\tok$", refs, re.M)
    if "BROKEN" in refs:
        out.append(("reference", False, "references.txt lists a broken reference"))
    elif not refs:
        out.append(("reference", False, "references.txt is missing: run RecordAccessEvidence"))
    elif early_bound and not has_ref:
        out.append(("reference", False, "the module names a library the project does not reference"))
    else:
        out.append(("reference", True, "the module compiles against what the project references"))

    mark_runs = [runs.get("MarkPaid"), runs.get("MarkPaid again")]
    if re.search(r"On Error Resume Next", code, re.I):
        out.append(("error handling", False, "an error is still skipped and the function carries on"))
    elif any(r is None for r in mark_runs):
        out.append(("error handling", False, "runs.txt has no MarkPaid runs: run RecordAccessEvidence"))
    elif any(r[0] == "True" and r[-1] != "PAID" for r in mark_runs if r):
        out.append(("error handling", False, "MarkPaid said it worked and the row did not change"))
    else:
        out.append(("error handling", True, "a failure is no longer reported as a success"))

    if re.search(r'"[A-Za-z]:\\|\\Users\\|\\Desktop\\', code):
        out.append(("path", False, "a path still depends on one person's computer"))
    else:
        out.append(("path", True, "no path tied to one computer"))

    if re.search(r"dbOpenSnapshot|dbOpenForwardOnly", mark, re.I):
        out.append(("recordset", False, "MarkPaid opens a recordset that cannot be edited"))
    elif any(r is None or r[-1] != "PAID" for r in mark_runs):
        out.append(("recordset", False, "MarkPaid did not leave the claim PAID in runs.txt"))
    else:
        out.append(("recordset", True, "the update reaches the table"))

    export_runs = [runs.get("ExportPended"), runs.get("ExportPended again")]
    fixed_number = re.search(r"#\s*1\b", export)
    closes_on_error = "close" in handler_part(export).lower()
    if any(r is None for r in export_runs):
        out.append(("file", False, "runs.txt has no ExportPended runs: run RecordAccessEvidence"))
    elif any(not r[0].lstrip("-").isdigit() or int(r[0]) < 0 or r[0] != r[-1] for r in export_runs if r):
        out.append(("file", False, "a run of ExportPended failed or wrote the wrong number of rows"))
    elif fixed_number:
        out.append(("file", False, "the file number is fixed instead of taken from FreeFile"))
    elif not closes_on_error:
        out.append(("file", False, "the file is not closed when the export fails"))
    else:
        out.append(("file", True, "two runs in a row, and the file is closed on every path"))
    return out


# ---------------------------------------------------------------- kafka and pyspark


def expected_events() -> dict[str, Any]:
    events = [json.loads(ln) for ln in (HERE / "kafka-pyspark" / "data" / "events.jsonl").read_text().splitlines()]
    by: dict[str, dict[str, float]] = {}
    for e in events:
        s = by.setdefault(e["status"], {"count": 0, "amount": 0.0})
        s["count"] += 1
        s["amount"] += e["amount"]
    return {"rows": len(events), "distinct": len({e["claim_id"] for e in events}), "by": by}


def check_kafka_pyspark(path: Path) -> Result:
    ev = read_json(path)
    want = expected_events()
    out: Result = []
    parts = ev.get("partitions") or []
    total = sum(int(p.get("end_offset", 0)) for p in parts)
    if len(parts) != 3:
        out.append(("topic", False, "the topic should have three partitions"))
    elif total != 2 * want["rows"]:
        out.append(("topic", False, "the partitions do not hold both produces of the data file"))
    else:
        out.append(("topic", True, "three partitions holding both produces"))

    lags = ev.get("consumers") or []
    if len({c.get("partition") for c in lags}) != len(parts) or not lags:
        out.append(("consumer group", False, "the group has not read every partition"))
    elif any(str(c.get("lag")).strip() != "0" for c in lags):
        out.append(("consumer group", False, "the group still has lag on at least one partition"))
    else:
        out.append(("consumer group", True, "no lag on any partition"))

    if ev.get("consumed") != want["rows"]:
        out.append(("consumed file", False, "out/consumed.jsonl does not hold one produce of the data file"))
    else:
        out.append(("consumed file", True, "one full produce consumed"))

    job = ev.get("job") or {}
    got = job.get("by_status") or {}
    same = (
        job.get("rows") == want["rows"]
        and job.get("distinct_claims") == want["distinct"]
        and set(got) == set(want["by"])
        and all(
            got[s].get("count") == v["count"] and abs(float(got[s].get("amount", 0)) - v["amount"]) < 0.01
            for s, v in want["by"].items()
        )
    )
    out.append(("spark job", same, "totals match the data file" if same else "the job totals do not match the data"))
    return out


# ---------------------------------------------------------------- bitbucket

PIPELINE = re.compile(r"^https://bitbucket\.org/[\w.-]+/[\w.-]+/pipelines/results/\d+/?$")


def check_bitbucket(path: Path) -> Result:
    ev = read_json(path)
    gh, bb = ev.get("github") or {}, ev.get("bitbucket") or {}
    out: Result = []
    if not gh:
        out.append(("mirror", False, "no branches were read from origin"))
    else:
        missing = [b for b in gh if b not in bb]
        behind = [b for b in gh if b in bb and bb[b] != gh[b]]
        if missing:
            out.append(("mirror", False, f"{len(missing)} branch(es) on GitHub are not on Bitbucket"))
        elif behind:
            out.append(("mirror", False, f"{len(behind)} branch(es) point at another commit on Bitbucket"))
        else:
            out.append(("mirror", True, f"all {len(gh)} branches match"))
    url_ok = bool(PIPELINE.match(str(ev.get("pipeline_url", ""))))
    out.append(
        ("pipeline address", url_ok, "a pipeline result page" if url_ok else "not a Bitbucket pipeline result page")
    )
    ok = ev.get("result") == "SUCCESSFUL"
    out.append(("pipeline result", ok, "successful" if ok else "the run was not successful; read its log"))
    return out


LABS: dict[str, tuple[Callable[[Path], Result], Path]] = {
    "integration-services": (check_integration_services, EVIDENCE / "integration-services.json"),
    "access": (check_access, EVIDENCE / "access"),
    "kafka-pyspark": (check_kafka_pyspark, EVIDENCE / "kafka-pyspark.json"),
    "bitbucket": (check_bitbucket, EVIDENCE / "bitbucket.json"),
}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("lab", choices=sorted(LABS))
    parser.add_argument("--evidence")
    args = parser.parse_args(argv)
    check, default = LABS[args.lab]
    try:
        results = check(Path(args.evidence) if args.evidence else default)
    except NoEvidence as exc:
        print(f"CANNOT CHECK {args.lab}: {exc}")
        return 2
    for name, ok, why in results:
        print(f"{'PASS' if ok else 'FAIL'}  {name}: {why}")
    passed = all(ok for _, ok, _ in results)
    print(f"{'PASS' if passed else 'FAIL'} {args.lab}: {sum(ok for _, ok, _ in results)} of {len(results)} checks")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
