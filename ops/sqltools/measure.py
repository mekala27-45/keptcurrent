"""Measure a SQL tuning before and after: logical reads, CPU and elapsed time, the actual plan, the result.

Usage:
  python -m ops.sqltools.measure build                 create the database and load the generated rows
  python -m ops.sqltools.measure run S01 [S02 ...]     measure the worked tunings and write evidence
  python -m ops.sqltools.measure side S04 after        measure one side (the practice checkers use this)

Connection: KC_SQL_CONN, an ODBC connection string. Each measured call runs once to warm the
cache and then five times; reads come from the last run, times are medians. A tuning counts
only if the result is the same before and after, and the reads (or CPU) fall.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import statistics
import sys
import xml.etree.ElementTree as ET
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[2]
SQL = ROOT / "ops" / "sql"
RUNS = 5
READS = re.compile(r"logical reads (\d+)")
EXEC_TIME = re.compile(r"SQL Server Execution Times:\s*CPU time = (\d+) ms,\s*elapsed time = (\d+) ms", re.S)
SHOWPLAN = "{http://schemas.microsoft.com/sqlserver/2004/07/showplan}"


def connect(database: str = "kclab") -> Any:
    import pyodbc

    conn_str = os.environ.get("KC_SQL_CONN")
    if not conn_str:
        raise SystemExit("set KC_SQL_CONN to an ODBC connection string for the lab server")
    if database:
        conn_str = re.sub(r"DATABASE=[^;]*;?", "", conn_str) + f";DATABASE={database}"
    return pyodbc.connect(conn_str, autocommit=True)


def resolve(name: str) -> Path:
    """Lab files live under ops/sql; practice answers live under practice/ at the repository root."""
    return ROOT / name if name.startswith("practice/") else SQL / name


def batches(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    parts = re.split(r"^\s*GO\s*$", text, flags=re.M | re.I)
    return [p.strip() for p in parts if p.strip() and not all(line.startswith("--") for line in p.strip().splitlines())]


def execute_file(cur: Any, path: Path) -> None:
    for batch in batches(path):
        cur.execute(batch)
        while cur.nextset():
            pass


@dataclass
class Measured:
    reads: int
    cpu_ms: float
    elapsed_ms: float
    rows: int
    result_sha256: str
    operators: list[str] = field(default_factory=list)
    plan_file: str = ""


def drain(cur: Any) -> tuple[list[tuple[Any, ...]], list[str], list[str]]:
    """Every row, every showplan document and every message of the batch just executed."""
    rows: list[tuple[Any, ...]] = []
    plans: list[str] = []
    messages: list[str] = []
    while True:
        messages += [str(m[1]) for m in (cur.messages or [])]
        if cur.description:
            name = cur.description[0][0] or ""
            fetched = cur.fetchall()
            if "Showplan" in name:
                plans += [str(r[0]) for r in fetched]
            else:
                rows += [tuple(r) for r in fetched]
        if not cur.nextset():
            messages += [str(m[1]) for m in (cur.messages or [])]
            break
    return rows, plans, messages


def operators(plan_xml: str) -> list[str]:
    root = ET.fromstring(plan_xml)
    return sorted({op.get("PhysicalOp", "") for op in root.iter(f"{SHOWPLAN}RelOp")})


def result_hash(rows: list[tuple[Any, ...]]) -> str:
    material = "\n".join(sorted("|".join(str(v) for v in r) for r in rows))
    return hashlib.sha256(material.encode()).hexdigest()


def measure_side(cur: Any, side: dict[str, Any], out_dir: Path, label: str) -> Measured:
    for setup in side.get("setup", []):
        execute_file(cur, resolve(setup))
    measure = resolve(side["measure"])
    statement = "\n".join(batches(measure))
    reads: list[int] = []
    cpu: list[float] = []
    elapsed: list[float] = []
    rows: list[tuple[Any, ...]] = []
    plans: list[str] = []
    result_rows: list[tuple[Any, ...]] = []
    for run in range(RUNS + 1):
        if side.get("rollback"):
            cur.execute("BEGIN TRANSACTION")
        cur.execute("SET STATISTICS IO ON; SET STATISTICS TIME ON; SET STATISTICS XML ON;")
        cur.execute(statement)
        rows, plans, messages = drain(cur)
        cur.execute("SET STATISTICS XML OFF; SET STATISTICS TIME OFF; SET STATISTICS IO OFF;")
        if side.get("result"):
            cur.execute("\n".join(batches(resolve(side["result"]))))
            result_rows = [tuple(r) for r in cur.fetchall()]
        if side.get("rollback"):
            cur.execute("IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION")
        text = "\n".join(messages)
        if run == 0:
            continue
        reads.append(sum(int(n) for n in READS.findall(text)))
        times = EXEC_TIME.findall(text)
        cpu.append(sum(float(c) for c, _ in times))
        elapsed.append(sum(float(e) for _, e in times))
    plan_file = out_dir / f"{label}.sqlplan"
    if plans:
        plan_file.write_text(plans[-1], encoding="utf-8")
    compared = result_rows if side.get("result") else rows
    return Measured(
        reads=reads[-1],
        cpu_ms=statistics.median(cpu),
        elapsed_ms=statistics.median(elapsed),
        rows=len(compared),
        result_sha256=result_hash(compared),
        operators=sorted({o for p in plans for o in operators(p)}),
        plan_file=(plan_file.relative_to(ROOT).as_posix() if plan_file.is_relative_to(ROOT) else str(plan_file))
        if plans
        else "",
    )


def check_side(cur: Any, side: dict[str, Any]) -> dict[str, Any]:
    for setup in side.get("setup", []):
        execute_file(cur, resolve(setup))
    cur.execute("\n".join(batches(resolve(side["check"]))))
    rows, _, _ = drain(cur)
    ok, detail = rows[-1]
    return {"ok": bool(ok), "detail": str(detail)}


def load_tunings() -> dict[str, Any]:
    data: dict[str, Any] = yaml.safe_load((SQL / "tuning" / "tunings.yaml").read_text(encoding="utf-8"))["tunings"]
    return data


def run_tuning(cur: Any, tid: str, spec: dict[str, Any], out_root: Path) -> dict[str, Any]:
    out_dir = out_root / tid
    out_dir.mkdir(parents=True, exist_ok=True)
    result: dict[str, Any] = {"id": tid, "title": spec["title"], "pattern": spec["pattern"], "kind": spec["kind"]}
    try:
        if "check" in spec["before"]:
            result["before"] = check_side(cur, spec["before"])
            result["after"] = check_side(cur, spec["after"])
            result["kept_result"] = True
            result["improved"] = (not result["before"]["ok"]) and result["after"]["ok"]
        else:
            before = measure_side(cur, spec["before"], out_dir, "before")
            after = measure_side(cur, spec["after"], out_dir, "after")
            metric = spec.get("metric", "reads")
            b, a = (before.cpu_ms, after.cpu_ms) if metric == "cpu" else (before.reads, after.reads)
            cut = 1 - (a / b) if b else 0.0
            result.update(
                before=asdict(before),
                after=asdict(after),
                metric=metric,
                cut=round(cut, 4),
                kept_result=before.result_sha256 == after.result_sha256 and before.rows == after.rows,
            )
            result["improved"] = result["kept_result"] and cut >= float(spec.get("min_cut", 0.3))
    finally:
        for teardown in spec.get("teardown", []):
            execute_file(cur, resolve(teardown))
    result["measured_at"] = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    return result


def server_facts(cur: Any) -> dict[str, Any]:
    cur.execute("SELECT @@VERSION, SERVERPROPERTY('Edition'), SERVERPROPERTY('Collation')")
    version, edition, collation = cur.fetchone()
    cur.execute("SELECT COUNT(*) FROM dbo.claim")
    claims = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM dbo.payment")
    payments = cur.fetchone()[0]
    return {
        "version": str(version).splitlines()[0],
        "edition": str(edition),
        "collation": str(collation),
        "claims": claims,
        "payments": payments,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("build")
    run = sub.add_parser("run")
    run.add_argument("ids", nargs="*")
    run.add_argument("--out", default="evidence/sql")
    one = sub.add_parser("side")
    one.add_argument("id")
    args = parser.parse_args(argv)
    if args.command == "build":
        conn = connect(database="master")
        cur = conn.cursor()
        for name in ("01-schema.sql", "02-data.sql"):
            execute_file(cur, SQL / "schema" / name)
        print("database kclab built")
        return 0
    conn = connect()
    cur = conn.cursor()
    tunings = load_tunings()
    if args.command == "side":
        out = run_tuning(cur, args.id, tunings[args.id], ROOT / "scan" / "work" / "sql-check")
        print(json.dumps(out, indent=1, default=str))
        return 0 if out["improved"] else 1
    ids = args.ids or [k for k, v in tunings.items() if v["kind"] == "worked"]
    out_root = ROOT / args.out
    out_root.mkdir(parents=True, exist_ok=True)
    results = [run_tuning(cur, tid, tunings[tid], out_root) for tid in ids]
    summary = {"server": server_facts(cur), "runs_per_side": RUNS, "tunings": results}
    (out_root / "tunings.json").write_text(json.dumps(summary, indent=1, default=str) + "\n", encoding="utf-8")
    for r in results:
        if "cut" in r:
            print(
                f"{r['id']}: reads {r['before']['reads']} to {r['after']['reads']}, cut {r['cut']:.1%}, "
                f"result kept {r['kept_result']}, plan {r['before']['operators']} to {r['after']['operators']}"
            )
        else:
            print(f"{r['id']}: before {r['before']}, after {r['after']}")
    return 0 if all(r["improved"] for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
