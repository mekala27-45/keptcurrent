"""The nightly report moves from a Windows scheduled task to a Linux timer.

Parity runs the PowerShell job and the port on the same input and compares bytes. The other tests pin the
four differences found on the way, the exit codes, and a cutover that rolls back to the exact bytes.
"""

from __future__ import annotations

import csv
import io
import json
import os
import shutil
from datetime import UTC, datetime
from pathlib import Path

import pytest

from ops.migrate.report import cutover, daily_report, parity

NEEDS_PWSH = pytest.mark.skipif(
    parity.pwsh() is None and os.environ.get("KC_REQUIRE_PWSH") != "1", reason="PowerShell 7 is not installed"
)


@NEEDS_PWSH
def test_parity_byte_for_byte(tmp_path: Path) -> None:
    results = parity.run_all(tmp_path / "parity.json")
    assert [r.case for r in results if not r.same] == []
    assert len(results) == 4
    assert json.loads((tmp_path / "parity.json").read_text())[0]["same"] is True


def naive(rows: list[dict[str, str]]) -> bytes:
    """What a first port looks like: case sensitive groups, Python float text, LF."""
    groups: dict[str, list[float]] = {}
    for r in rows:
        groups.setdefault(r["provider_id"], []).append(float(r["amount"]))
    lines = ["provider_id,claims,amount"] + [f"{k},{len(v)},{sum(v)}" for k, v in sorted(groups.items())]
    return ("\n".join(lines) + "\n").encode()


def test_the_differences_a_naive_port_misses() -> None:
    rows = list(csv.DictReader(io.StringIO(parity.EDGE_CASES)))
    port = daily_report.render(rows, "\r\n").decode()
    first = naive(rows).decode()
    assert "prv0001,2,0.3\r\n" in port  # one group, first spelling kept, 15 digit text
    assert "PRV0001,1,0.2" in first and "prv0001,1,0.1" in first  # case split the group
    assert "PRV0004,1,123456789.123457\r\n" in port
    assert "123456789.12345679" in first
    assert "PRV0002,2,30.5" in port and "\r\n" not in first


def test_file_date_is_eastern_whatever_the_server_zone() -> None:
    late_evening_eastern = datetime(2026, 12, 12, 3, 30, tzinfo=UTC)  # 22:30 on Dec 11 in New York
    assert daily_report.run_date(late_evening_eastern).isoformat() == "2026-12-11"


def test_exit_codes_match_the_windows_job(tmp_path: Path) -> None:
    assert daily_report.main(["--root", str(tmp_path), "--date", "20261211"]) == 2
    assert "input not found" in (tmp_path / "logs" / "report.log").read_text()
    bad = tmp_path / "out" / "export" / "claims-20261211.csv"
    bad.parent.mkdir(parents=True)
    bad.write_text("claim_ref,provider_id,amount\nCLM-1,PRV0001,not a number\n")
    assert daily_report.main(["--root", str(tmp_path), "--date", "20261211"]) == 3


def test_default_output_is_crlf_like_windows(tmp_path: Path) -> None:
    src = tmp_path / "out" / "export" / "claims-20261211.csv"
    src.parent.mkdir(parents=True)
    src.write_text(parity.EDGE_CASES)
    assert daily_report.main(["--root", str(tmp_path), "--date", "20261211"]) == 0
    body = (tmp_path / "out" / "report" / "report-20261211.csv").read_bytes()
    assert body.count(b"\r\n") == body.count(b"\n") == 6


@pytest.fixture
def estate(tmp_path: Path) -> dict[str, Path]:
    definition = tmp_path / "definitions" / "50-report.psd1"
    definition.parent.mkdir()
    shutil.copy("ops/tasks/definitions/50-report.psd1", definition)
    passed = tmp_path / "parity.json"
    passed.write_text(json.dumps([{"case": "x", "same": True}]))
    return {"definition": definition, "units": tmp_path / "systemd", "parity": passed, "journal": tmp_path / "j.jsonl"}


def test_cutover_then_rollback_restores_the_exact_bytes(estate: dict[str, Path]) -> None:
    before = cutover.snapshot(estate["definition"], estate["units"])
    assert cutover.cutover(estate["definition"], estate["units"], estate["parity"], estate["journal"]) == "done"
    assert "Enabled           = $false" in estate["definition"].read_text()
    assert sorted(p.name for p in estate["units"].iterdir()) == ["kc-report.service", "kc-report.timer"]
    assert cutover.cutover(estate["definition"], estate["units"], estate["parity"], estate["journal"]) == "already done"
    assert cutover.rollback(estate["definition"], estate["units"], estate["journal"]) == "done"
    assert cutover.snapshot(estate["definition"], estate["units"]) == before
    assert cutover.rollback(estate["definition"], estate["units"], estate["journal"]) == "already done"
    steps = [(e["step"], e["outcome"]) for e in map(json.loads, estate["journal"].read_text().splitlines())]
    assert steps == [
        ("snapshot", "taken"),
        ("linux timer", "installed"),
        ("windows task", "disabled"),
        ("cutover", "done"),
        ("cutover", "already done"),
        ("windows task", "enabled"),
        ("linux timer", "removed"),
        ("rollback", "done"),
        ("rollback", "already done"),
    ]


def test_cutover_refuses_without_passing_parity(estate: dict[str, Path]) -> None:
    estate["parity"].write_text(json.dumps([{"case": "edge", "same": False}]))
    before = cutover.snapshot(estate["definition"], estate["units"])
    with pytest.raises(cutover.CutoverError, match="Parity has not passed"):
        cutover.cutover(estate["definition"], estate["units"], estate["parity"], estate["journal"])
    assert cutover.snapshot(estate["definition"], estate["units"]) == before


def test_timer_keeps_the_windows_schedule() -> None:
    timer = Path("ops/migrate/report/systemd/kc-report.timer").read_text()
    task = Path("ops/tasks/definitions/50-report.psd1").read_text()
    assert "Daily             = '02:00'" in task
    assert "OnCalendar=*-*-* 02:00:00 America/New_York" in timer
    service = Path("ops/migrate/report/systemd/kc-report.service").read_text()
    assert "TimeLimitMinutes  = 30" in task and "TimeoutStartSec=30min" in service
