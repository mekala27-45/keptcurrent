"""Run the Windows job and the Linux port on the same input and compare the output byte for byte.

The PowerShell job writes the newline of the machine it runs on: LF under PowerShell 7 on Linux, CRLF on
Windows. The port is run with the same newline as the machine, so the comparison is exact, not normalized.
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from dataclasses import asdict, dataclass
from pathlib import Path

from ops.migrate.report import daily_report

REPO = Path(__file__).resolve().parents[3]
JOB = REPO / "ops" / "tasks" / "jobs" / "New-DailyReport.ps1"
EXPORT = REPO / "ops" / "tasks" / "jobs" / "Invoke-ClaimExport.ps1"


def pwsh() -> str | None:
    found = shutil.which("pwsh") or str(Path.home() / ".dotnet" / "tools" / "pwsh")
    return found if Path(found).exists() else None


@dataclass
class Parity:
    case: str
    rows: int
    powershell_job_sha256: str
    python_port_sha256: str
    same: bool
    newline: str


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def generated_input(folder: Path, count: int) -> Path:
    """Generated claims from the lab's own export job (Get-GeneratedClaim, fixed seed). No real data."""
    exe = pwsh()
    if exe is None:
        raise RuntimeError("PowerShell 7 is needed to make the generated input")
    subprocess.run([exe, "-NoProfile", "-File", str(EXPORT), "-Root", str(folder), "-Count", str(count)], check=True)
    return next((folder / "out" / "export").glob("claims-*.csv"))


def compare(case: str, source: Path, stamp: str = "20261211") -> Parity:
    exe = pwsh()
    if exe is None:
        raise RuntimeError("PowerShell 7 is needed for the parity test")
    newline = "crlf" if os.name == "nt" else "lf"
    with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
        for root in (Path(a), Path(b)):
            (root / "out" / "export").mkdir(parents=True)
            shutil.copy(source, root / "out" / "export" / f"claims-{stamp}.csv")
        rel = f"out/export/claims-{stamp}.csv"
        subprocess.run([exe, "-NoProfile", "-File", str(JOB), "-Root", a, "-InputFile", rel], check=True)
        old = next((Path(a) / "out" / "report").glob("report-*.csv")).read_bytes()
        code = daily_report.main(["--root", b, "--input", rel, "--date", stamp, "--newline", newline])
        if code != 0:
            raise RuntimeError(f"the port exited {code}")
        new = (Path(b) / "out" / "report" / f"report-{stamp}.csv").read_bytes()
    rows = max(old.count(b"\n") - 1, 0)
    return Parity(case, rows, _sha(old), _sha(new), old == new, newline)


EDGE_CASES = (
    "claim_ref,member_id,provider_id,amount\r\n"
    "CLM-0000000001,M100001,PRV0002,10\r\n"
    "CLM-0000000002,M100002,prv0001,0.1\r\n"
    "CLM-0000000003,M100003,PRV0001,0.2\r\n"
    "CLM-0000000004,M100004,PRV0002,20.5\r\n"
    "CLM-0000000005,M100005,Prv0010,100\r\n"
    "CLM-0000000006,M100006,PRV0003,1e2\r\n"
    "CLM-0000000007,M100007,PRV0004,123456789.123456789\r\n"
)


def run_all(out: Path | None = None) -> list[Parity]:
    results = []
    with tempfile.TemporaryDirectory() as work:
        w = Path(work)
        for count in (50, 2000):
            results.append(compare(f"generated, {count} rows", generated_input(w / str(count), count)))
        edge = w / "edge.csv"
        edge.write_bytes(EDGE_CASES.encode())
        results.append(compare("edge cases: mixed case ids, 0.1 + 0.2, integers, exponent", edge))
        header_only = w / "empty.csv"
        header_only.write_bytes(b"claim_ref,member_id,provider_id,amount\r\n")
        results.append(compare("header only", header_only))
    if out:
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps([asdict(r) for r in results], indent=2) + "\n", encoding="utf-8")
    return results


if __name__ == "__main__":
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    found = run_all(target)
    for r in found:
        print(f"{'same' if r.same else 'DIFFERENT'}  {r.case}  rows={r.rows}  newline={r.newline}")
    sys.exit(0 if all(r.same for r in found) else 1)
