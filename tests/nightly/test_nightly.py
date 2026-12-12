"""The nightly job compares two nights and opens one issue per unit that changed, once.

Snapshots are built from small generated findings so each rule is pinned on its own:
a new finding, a finding that crossed its grace period, a finding newly on the known
exploited list, a quiet night, a first night, and findings that closed or are mitigated.
"""

from __future__ import annotations

from datetime import date
from pathlib import Path
from typing import Any

import pytest

from ops.nightly import issues, night
from ops.nightly.__main__ import main as nightly_main
from policy import status as policy_status

ROOT = Path(__file__).resolve().parents[2]
POLICY = {
    "not_allowed": ["very high", "high"],
    "grace_days": {"very high": 7, "high": 30, "medium": 90, "low": 180, "very low": 365},
    "known_exploited_grace_days": 3,
    "scan_every_days": 7,
}


def finding(fid: str, unit: str = "claims-intake", severity: str = "high", **extra: Any) -> dict[str, Any]:
    row: dict[str, Any] = {
        "finding_id": fid,
        "unit": unit,
        "file": f"estate/{unit}/src/App.java",
        "line": 10,
        "weakness_class": "vulnerable-dependency",
        "severity": severity,
        "package": "org.example:lib",
        "version": "1.0.0",
        "advisories": ["CVE-2099-0001"],
        "status": "open",
        "first_seen": "2026-12-01T04:00:00Z",
    }
    row.update(extra)
    return row


def prio(listed: bool) -> policy_status.Priority:
    cves = ["CVE-2099-0001"]
    return policy_status.Priority(listed, None, True, cves, cves if listed else [])


def snap(
    rows: list[dict[str, Any]],
    as_of: str,
    prios: dict[str, policy_status.Priority] | None = None,
    carry: dict[str, Any] | None = None,
    mitigations: list[policy_status.Mitigation] | None = None,
) -> dict[str, Any]:
    return night.build(
        rows,
        as_of=date.fromisoformat(as_of),
        policy=POLICY,
        mitigations=mitigations or [],
        prios=prios or {},
        carry=carry,
        source="test",
        kev_catalog="2099.01.01",
    )


def test_first_night_compares_nothing() -> None:
    tonight = snap([finding("a")], "2026-12-02")
    assert night.compare(None, tonight) == []


def test_quiet_night_changes_nothing() -> None:
    last = snap([finding("a"), finding("b", unit="deploy")], "2026-12-02")
    tonight = snap([finding("a"), finding("b", unit="deploy")], "2026-12-03", carry=last)
    assert night.compare(last, tonight) == []


def test_new_finding_marks_its_unit_only() -> None:
    last = snap([finding("a")], "2026-12-02")
    tonight = snap([finding("a"), finding("b", unit="deploy")], "2026-12-03", carry=last)
    assert [(c.unit, c.new) for c in night.compare(last, tonight)] == [("deploy", ["b"])]


def test_finding_crosses_its_grace_period() -> None:
    rows = [finding("a", severity="very high")]
    last = snap(rows, "2026-12-08")
    tonight = snap(rows, "2026-12-09", carry=last)
    assert last["findings"]["a"]["past_grace"] is False
    assert [(c.unit, c.crossed_grace) for c in night.compare(last, tonight)] == [("claims-intake", ["a"])]


def test_crossed_once_is_not_reported_again() -> None:
    rows = [finding("a", severity="very high")]
    last = snap(rows, "2026-12-09")
    tonight = snap(rows, "2026-12-10", carry=last)
    assert night.compare(last, tonight) == []


def test_medium_finding_never_crosses_a_held_grace() -> None:
    rows = [finding("a", severity="medium", first_seen="2026-01-01T00:00:00Z")]
    last = snap(rows, "2026-12-08")
    tonight = snap(rows, "2026-12-09", carry=last)
    assert tonight["findings"]["a"]["past_grace"] is False
    assert night.compare(last, tonight) == []


def test_newly_on_the_known_exploited_list() -> None:
    rows = [finding("a", severity="medium", first_seen="2026-12-08T00:00:00Z")]
    last = snap(rows, "2026-12-09", prios={"a": prio(False)})
    tonight = snap(rows, "2026-12-10", prios={"a": prio(True)}, carry=last)
    [change] = night.compare(last, tonight)
    assert change.newly_known_exploited == ["a"]
    assert change.crossed_grace == []


def test_listing_shortens_grace_and_counts_both() -> None:
    rows = [finding("a", severity="medium", first_seen="2026-12-01T00:00:00Z")]
    last = snap(rows, "2026-12-09", prios={"a": prio(False)})
    tonight = snap(rows, "2026-12-10", prios={"a": prio(True)}, carry=last)
    [change] = night.compare(last, tonight)
    assert change.newly_known_exploited == ["a"]
    assert change.crossed_grace == ["a"]


def test_first_seen_survives_a_scan_from_an_empty_store() -> None:
    last = snap([finding("a", severity="very high")], "2026-12-08")
    rescanned = [finding("a", severity="very high", first_seen="2026-12-09T04:00:00Z")]
    tonight = snap(rescanned, "2026-12-09", carry=last)
    assert tonight["findings"]["a"]["first_seen"] == "2026-12-01"
    assert tonight["findings"]["a"]["past_grace"] is True


def test_closed_and_mitigated_findings_open_nothing() -> None:
    mitigation = policy_status.Mitigation(
        "MIT-T1",
        {"unit": "claims-intake", "file": "estate/claims-intake/src/App.java", "weakness_class": "sql-injection"},
        "by design",
        "t",
        "s",
        "r",
        "v",
        "a",
        date(2026, 12, 1),
        date(2027, 12, 1),
    )
    last = snap([finding("a"), finding("b")], "2026-12-02")
    mitigated = finding("c", weakness_class="sql-injection", package="", version="")
    tonight = snap([finding("a"), mitigated], "2026-12-03", carry=last, mitigations=[mitigation])
    assert "c" not in tonight["findings"]
    assert night.closed_since(last, tonight) == ["b"]
    assert night.compare(last, tonight) == []


class FakeGitHub:
    def __init__(self) -> None:
        self.issues: dict[int, dict[str, Any]] = {}
        self.calls: list[str] = []

    def open_issues(self, label: str) -> list[dict[str, Any]]:
        self.calls.append("open_issues")
        return [{"number": n, "body": i["body"]} for n, i in self.issues.items() if label in i["labels"]]

    def comments(self, number: int) -> list[dict[str, Any]]:
        return [{"body": b} for b in self.issues[number]["comments"]]

    def ensure_label(self, label: str) -> None:
        self.calls.append("ensure_label")

    def create_issue(self, title: str, body: str, label: str) -> int:
        number = len(self.issues) + 100
        self.issues[number] = {"title": title, "body": body, "labels": [label], "comments": []}
        return number

    def add_comment(self, number: int, body: str) -> None:
        self.issues[number]["comments"].append(body)


def two_units_changed() -> tuple[list[night.UnitChange], dict[str, Any]]:
    last = snap([finding("a")], "2026-12-02")
    tonight = snap([finding("a"), finding("b"), finding("c", unit="deploy")], "2026-12-03", carry=last)
    return night.compare(last, tonight), tonight


def test_one_issue_per_changed_unit() -> None:
    gh = FakeGitHub()
    changes, tonight = two_units_changed()
    log = issues.report(gh, changes, tonight, "2026-12-02", "run-url")
    assert log == ["claims-intake: opened issue 100", "deploy: opened issue 101"]
    assert [i["title"] for i in gh.issues.values()] == [
        "nightly: claims-intake changed on 2026-12-03",
        "nightly: deploy changed on 2026-12-03",
    ]
    assert "`b`" in gh.issues[100]["body"] and "`c`" not in gh.issues[100]["body"]


def test_second_run_the_same_night_adds_nothing() -> None:
    gh = FakeGitHub()
    changes, tonight = two_units_changed()
    issues.report(gh, changes, tonight, "2026-12-02", "")
    log = issues.report(gh, changes, tonight, "2026-12-02", "")
    assert len(gh.issues) == 2
    assert all("already has tonight's changes" in line for line in log)


def test_a_later_night_comments_on_the_open_issue() -> None:
    gh = FakeGitHub()
    changes, tonight = two_units_changed()
    issues.report(gh, changes, tonight, "2026-12-02", "")
    later = snap([finding("a"), finding("b"), finding("d")], "2026-12-04", carry=tonight)
    log = issues.report(gh, night.compare(tonight, later), later, "2026-12-03", "")
    assert log == ["claims-intake: added tonight's changes to issue 100"]
    assert len(gh.issues) == 2 and "`d`" in gh.issues[100]["comments"][0]


def test_quiet_night_calls_github_not_at_all() -> None:
    gh = FakeGitHub()
    tonight = snap([finding("a")], "2026-12-03")
    assert issues.report(gh, [], tonight, "2026-12-02", "") == []
    assert gh.calls == []


def test_the_job_never_opens_a_fix() -> None:
    source = "\n".join(p.read_text(encoding="utf-8") for p in (ROOT / "ops" / "nightly").glob("*.py"))
    for forbidden in ("/pulls", "/merges", "/git/refs", "git push", 'state": "closed'):
        assert forbidden not in source
    workflow = (ROOT / ".github" / "workflows" / "nightly.yml").read_text(encoding="utf-8")
    assert "contents: read" in workflow and "pull-requests" not in workflow


def test_dry_run_opens_nothing(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    committed = ["results/findings/findings.parquet", "evidence/feeds"]
    code = nightly_main(
        [
            "--findings",
            str(ROOT / committed[0]),
            "--feeds",
            str(ROOT / committed[1]),
            "--baseline",
            str(ROOT / committed[0]),
            "--as-of",
            "2026-12-10",
            "--write",
            str(tmp_path / "tonight.json"),
        ]
    )
    assert code == 0
    assert "nothing changed since last night. No issue opened." in capsys.readouterr().out
    assert (tmp_path / "tonight.json").is_file()
