"""Feeds, mitigations, grace periods and unit statuses."""

from __future__ import annotations

import gzip
import json
from datetime import date
from pathlib import Path
from typing import Any

import duckdb
import pytest
import yaml

from policy import feeds, status

ROOT = Path(__file__).resolve().parents[2]
FIX = ROOT / "tests" / "fixtures" / "feeds"
POLICY = yaml.safe_load((ROOT / "policy" / "policy.yaml").read_text(encoding="utf-8"))
AS_OF = date(2026, 12, 10)

# ------------------------------------------------------------ ported from unscheduled


def test_epss_reads_the_header_and_the_headerless_format() -> None:
    model, day = feeds.read_header("#model_version:v2026.06.15,score_date:2026-11-06T12:00:23Z")
    assert model == "v2026.06.15" and day == date(2026, 11, 6)
    scores, model, day = feeds.read_scores((FIX / "epss_scores-2021-04-14.csv.gz").read_bytes(), date(2021, 4, 14))
    assert model is None and day == date(2021, 4, 14)
    assert all(pct is None for _, pct in scores.values())
    scores, model, day = feeds.read_scores((FIX / "epss_scores-2026-11-06.csv.gz").read_bytes(), date(2026, 11, 7))
    assert model == "v2026.06.15" and day == date(2026, 11, 6)
    assert scores["CVE-1999-0002"][0] == pytest.approx(0.27858)


def test_epss_api_answer_gives_score_percentile_and_day() -> None:
    answer = json.loads(gzip.decompress((FIX / "epss_api_time_series.json.gz").read_bytes()))
    parsed = feeds.parse_epss_api(answer)
    assert parsed["CVE-2026-0001"][0] == pytest.approx(0.0014)
    assert parsed["CVE-2026-0001"][2] == "2026-11-07"


def test_kev_catalog_is_read_by_cve() -> None:
    catalog = json.loads(gzip.decompress((FIX / "kev_cisa_feed.json.gz").read_bytes()))
    version, rows = feeds.parse_kev(catalog)
    assert version == "2026.11.06"
    assert "CVE-2023-4966" in rows and rows["CVE-2023-4966"].date_added == "2023-10-18"


def entry(path: Path) -> feeds.LockEntry:
    sha, size = feeds.content_digest(path)
    return feeds.LockEntry(path.name, "https://example.com/x", sha, size, "2026-12-10T00:00:00Z", 1)


def test_a_file_that_matches_its_lock_passes(tmp_path: Path) -> None:
    f = tmp_path / "file.json"
    f.write_bytes(b'{"a": 1}')
    feeds.verify(f, entry(f))


def test_a_changed_file_fails_its_lock(tmp_path: Path) -> None:
    f = tmp_path / "file.json"
    f.write_bytes(b'{"a": 1}')
    e = entry(f)
    f.write_bytes(b'{"a": 2}')
    with pytest.raises(feeds.LockMismatch, match="does not match its lock"):
        feeds.verify(f, e)


def test_a_missing_file_fails_its_lock(tmp_path: Path) -> None:
    f = tmp_path / "file.json"
    f.write_bytes(b"x")
    e = entry(f)
    f.unlink()
    with pytest.raises(feeds.LockMismatch, match="missing"):
        feeds.verify(f, e)


def test_a_stored_answer_is_hashed_as_received(tmp_path: Path) -> None:
    e = feeds.store_raw(tmp_path, "a.json.gz", "https://example.com/a", b'{"x": 1}', 1)
    feeds.verify(tmp_path / "a.json.gz", e)


def test_fixed_versions_come_from_the_ranges_of_that_package() -> None:
    record = {
        "affected": [
            {
                "package": {"ecosystem": "PyPI", "name": "ecdsa"},
                "ranges": [{"events": [{"introduced": "0"}, {"fixed": "0.19.2"}]}],
            },
            {"package": {"ecosystem": "PyPI", "name": "other"}, "ranges": [{"events": [{"fixed": "9.9"}]}]},
        ]
    }
    assert feeds.fixed_versions(record, "ecdsa", "PyPI") == ["0.19.2"]


# ------------------------------------------------------------ mitigations


def mitigation(tmp_path: Path, **over: Any) -> Path:
    body = {
        "id": "MIT-900",
        "match": {"unit": "u", "package": "p", "advisories": ["GHSA-aaaa-bbbb-cccc"]},
        "action": "accept the risk",
        "technique": "t",
        "specifics": "s",
        "remaining_risk": "r",
        "verification": "v",
        "approver": "a",
        "approved": "2026-12-01",
        "expires": "2027-01-01",
    }
    body.update(over)
    path = tmp_path / f"{body['id']}.yaml"
    path.write_text(yaml.safe_dump(body))
    return path


def test_a_mitigation_needs_all_four_parts_and_an_approver(tmp_path: Path) -> None:
    with pytest.raises(status.MitigationError, match="remaining_risk"):
        status.load_mitigation(mitigation(tmp_path, remaining_risk=""))


def test_a_mitigation_action_must_be_one_of_the_four(tmp_path: Path) -> None:
    with pytest.raises(status.MitigationError, match="action"):
        status.load_mitigation(mitigation(tmp_path, action="it is fine"))


def test_a_mitigation_must_not_expire_before_approval(tmp_path: Path) -> None:
    with pytest.raises(status.MitigationError, match="expires before"):
        status.load_mitigation(mitigation(tmp_path, expires="2026-11-01"))


def dep(fid: str, advisories: list[str], st: str = "open") -> dict[str, Any]:
    return {
        "finding_id": fid,
        "unit": "u",
        "package": "p",
        "version": "1",
        "advisories": advisories,
        "weakness_class": "vulnerable-dependency",
        "file": "f",
        "status": st,
    }


def test_a_mitigation_covers_only_the_advisories_it_lists(tmp_path: Path) -> None:
    m = status.load_mitigation(mitigation(tmp_path))
    assert status.effective_status(dep("a", ["GHSA-aaaa-bbbb-cccc"]), [m], AS_OF) == ("mitigated", "MIT-900")
    new_advisory = dep("a", ["GHSA-aaaa-bbbb-cccc", "GHSA-dddd-eeee-ffff"])
    assert status.effective_status(new_advisory, [m], AS_OF)[0] == "open"


def test_an_expired_mitigation_reopens_the_finding(tmp_path: Path) -> None:
    m = status.load_mitigation(mitigation(tmp_path))
    assert status.effective_status(dep("a", ["GHSA-aaaa-bbbb-cccc"]), [m], date(2027, 1, 2))[0] == "reopened"


def test_the_worked_mitigations_load() -> None:
    loaded = status.load_mitigations(ROOT / "policy" / "mitigations")
    assert {m.action for m in loaded} == {"by environment", "accept the risk", "false positive"}


# ------------------------------------------------------------ statuses and grace periods


def snapshot(tmp_path: Path, rows: list[dict[str, Any]]) -> Path:
    con = duckdb.connect()
    con.execute(
        "CREATE TABLE findings (finding_id VARCHAR, unit VARCHAR, file VARCHAR, line INTEGER, weakness_class VARCHAR,"
        " cwe VARCHAR, severity VARCHAR, rules VARCHAR[], sources VARCHAR[], advisories VARCHAR[], package VARCHAR,"
        " version VARCHAR, dependency_path VARCHAR[], status VARCHAR, first_seen VARCHAR, last_seen VARCHAR,"
        " closed_at VARCHAR)"
    )
    for r in rows:
        con.execute(
            "INSERT INTO findings VALUES (?, ?, 'f', 1, ?, '', ?, [], [], [], '', '', [], ?, ?, ?, NULL)",
            [
                r["id"],
                r["unit"],
                r.get("cls", "sql-injection"),
                r["severity"],
                r.get("status", "open"),
                r["first_seen"],
                r.get("last_seen", "2026-12-10T00:00:00Z"),
            ],
        )
    out = tmp_path / "findings.parquet"
    con.execute(f"COPY findings TO '{out}' (FORMAT PARQUET)")
    return out


def test_unit_statuses_follow_the_grace_periods(tmp_path: Path) -> None:
    snap = snapshot(
        tmp_path,
        [
            {"id": "1", "unit": "clean", "severity": "medium", "first_seen": "2026-01-01T00:00:00Z"},
            {"id": "2", "unit": "young", "severity": "high", "first_seen": "2026-12-01T00:00:00Z"},
            {"id": "3", "unit": "old", "severity": "very high", "first_seen": "2026-11-20T00:00:00Z"},
        ],
    )
    units = status.evaluate(snap, [], POLICY, AS_OF, None)["units"]
    assert units["clean"]["status"] == "pass"
    assert units["young"]["status"] == "conditional"
    assert units["old"]["status"] == "did not pass"


def test_a_stale_scan_does_not_pass(tmp_path: Path) -> None:
    snap = snapshot(
        tmp_path,
        [
            {
                "id": "1",
                "unit": "u",
                "severity": "low",
                "first_seen": "2026-10-01T00:00:00Z",
                "last_seen": "2026-10-01T00:00:00Z",
            }
        ],
    )
    assert status.evaluate(snap, [], POLICY, AS_OF, None)["units"]["u"]["status"] == "did not pass"


def test_known_exploited_shortens_the_grace_period() -> None:
    f = {"finding_id": "x", "severity": "high", "effective": "open", "first_seen": "2026-12-05T00:00:00Z"}
    plain = status.unit_status([f], POLICY, {}, AS_OF, AS_OF)
    listed = status.unit_status([f], POLICY, {"x": status.Priority(True, 0.9, True, ["CVE-2021-44228"])}, AS_OF, AS_OF)
    assert plain["status"] == "conditional"
    assert listed["status"] == "did not pass"
