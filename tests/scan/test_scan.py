"""Parsers on real scanner output, stable fingerprints, the lifecycle, and the rule that a failed scan fails."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from scan import runner, sarif, scorecard
from scan.fingerprint import fingerprint
from scan.model import SEVERITIES, Finding, ScanFailed, ScanRecord
from scan.store import Store, merge

ROOT = Path(__file__).resolve().parents[2]
FIXTURES = ROOT / "tests" / "fixtures" / "sarif"


def parse(scanner: str, unit: str) -> list[Finding]:
    return sarif.read(
        FIXTURES / f"{scanner}.sarif",
        unit=unit,
        scanner=scanner,
        scanner_version="test",
        database_time="test",
        scan_root=ROOT,
        repo_root=ROOT,
    )


@pytest.mark.parametrize(
    ("scanner", "unit", "expect_class"),
    [
        ("semgrep", "claims-intake", "sql-injection"),
        ("spotbugs", "claims-intake", "sql-injection"),
        ("bandit", "audit-export", None),
        ("gitleaks", "eligibility-api", "hardcoded-credential"),
        ("psscriptanalyzer", "provider-sync", None),
        ("osv-scanner", "claims-intake", "vulnerable-dependency"),
        ("grype", "claims-intake", "vulnerable-dependency"),
    ],
)
def test_each_parser_maps_to_the_one_shape(scanner: str, unit: str, expect_class: str | None) -> None:
    found = parse(scanner, unit)
    assert found, scanner
    for f in found:
        assert f.severity in SEVERITIES
        assert f.unit == unit and f.scanner == scanner
        assert f.fingerprint and len(f.fingerprint) == 24
        assert f.file.startswith(f"estate/{unit}/"), f.file
    if expect_class:
        assert expect_class in {f.weakness_class for f in found}


def test_osv_results_carry_package_version_and_advisories() -> None:
    log4j = [f for f in parse("osv-scanner", "claims-intake") if f.package.endswith("log4j-core")]
    assert log4j and all(f.version == "2.14.1" for f in log4j)
    assert any(a.startswith("GHSA-") for f in log4j for a in f.advisories)


def test_grype_results_carry_package_and_version() -> None:
    found = parse("grype", "claims-intake")
    assert all(f.package and f.version for f in found)


def test_fingerprint_survives_lines_moving_and_changes_with_the_line() -> None:
    body = ["class A {", "  void f(String m) {", '    q("SELECT " + m);', "  }", "}"]
    before = fingerprint("rule", "A.java", body, 3)
    moved = ["// header", "", "", *body]
    assert fingerprint("rule", "A.java", moved, 6) == before
    changed = [*body[:2], '    q("SELECT ?", m);', *body[3:]]
    assert fingerprint("rule", "A.java", changed, 3) != before


def finding(scanner: str, line: int, cls: str = "sql-injection", file: str = "estate/claims-intake/X.java") -> Finding:
    return Finding("claims-intake", file, line, f"{scanner}-rule", cls, "CWE-89", "high", scanner, "1", "t", "m")


def test_duplicates_across_scanners_merge_and_keep_every_source() -> None:
    groups = merge([finding("semgrep", 10), finding("spotbugs", 11), finding("semgrep", 40)])
    assert len(groups) == 2
    assert {f.scanner for f in groups[0].members} == {"semgrep", "spotbugs"}


def records(scan_id: str) -> list[ScanRecord]:
    return [
        ScanRecord("claims-intake", s, "1", "t", f"{scan_id}.sarif", 1, "2026-12-10T00:00:00Z")
        for s in ("semgrep", "spotbugs")
    ]


def test_lifecycle_new_open_fixed_reopened(tmp_path: Path) -> None:
    store = Store(tmp_path / "f.duckdb")
    a = [finding("semgrep", 10), finding("spotbugs", 10)]
    assert store.ingest("s1", records("s1"), a, ["claims-intake"], "t1")["new"] == 1
    first = store.rows("SELECT finding_id, status FROM findings")
    assert store.ingest("s2", records("s2"), a, ["claims-intake"], "t2")["open"] == 1
    assert store.rows("SELECT finding_id FROM findings")[0]["finding_id"] == first[0]["finding_id"]
    assert store.ingest("s3", records("s3"), [], ["claims-intake"], "t3")["fixed"] == 1
    assert store.ingest("s4", records("s4"), a, ["claims-intake"], "t4")["reopened"] == 1
    statuses = [r["status"] for r in store.rows("SELECT status FROM history ORDER BY seen_at")]
    assert statuses == ["new", "open", "fixed", "reopened"]
    store.close()


def test_a_finding_is_not_fixed_when_its_scanner_did_not_run(tmp_path: Path) -> None:
    store = Store(tmp_path / "f.duckdb")
    store.ingest("s1", records("s1"), [finding("spotbugs", 10)], ["claims-intake"], "t1")
    only_semgrep = [r for r in records("s2") if r.scanner == "semgrep"]
    assert store.ingest("s2", only_semgrep, [], ["claims-intake"], "t2")["fixed"] == 0
    store.close()


def test_store_refuses_a_scan_that_ran_nothing(tmp_path: Path) -> None:
    store = Store(tmp_path / "f.duckdb")
    with pytest.raises(ValueError, match="ran no scanner"):
        store.ingest("s1", [], [], ["claims-intake"], "t1")
    store.close()


# ----------------------------------------------------------- a scan that did not run fails


def test_missing_sarif_is_a_failed_scan(tmp_path: Path) -> None:
    with pytest.raises(ScanFailed, match="wrote no SARIF"):
        runner.record("claims-intake", "semgrep", "1", "t", tmp_path / "none.sarif")


def test_sarif_with_no_runs_is_a_failed_scan(tmp_path: Path) -> None:
    out = runner.WORK / "test-empty.sarif"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"version": "2.1.0", "runs": []}))
    with pytest.raises(ScanFailed, match="no runs"):
        runner.record("claims-intake", "semgrep", "1", "t", out)
    out.unlink()


def test_a_missing_scanner_is_a_failed_scan(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(runner, "BIN", Path("/nonexistent"))
    monkeypatch.setattr(runner, "VENV_BIN", Path("/nonexistent"))
    monkeypatch.setattr(runner.shutil, "which", lambda name: None)
    with pytest.raises(ScanFailed, match="not installed"):
        runner.tool("semgrep")


def test_an_unexpected_exit_code_is_a_failed_scan() -> None:
    with pytest.raises(ScanFailed, match="exited 3"):
        runner.call(["sh", "-c", "exit 3"], ok={0, 1})


def test_grype_with_an_empty_database_is_a_failed_scan(monkeypatch: pytest.MonkeyPatch) -> None:
    answers = iter(["", '{"schemaVersion": "v6", "built": "", "valid": false}'])
    monkeypatch.setattr(runner, "call", lambda cmd, ok, **kw: next(answers))
    with pytest.raises(ScanFailed, match="no usable database"):
        runner.grype_db("grype")


def test_the_scan_command_exits_non_zero_when_any_scanner_failed(monkeypatch: pytest.MonkeyPatch) -> None:
    def boom(unit: str, folder: Path, only: set[str] | None = None) -> list[ScanRecord]:
        raise ScanFailed("semgrep exited 2")

    monkeypatch.setattr(runner, "run_unit", boom)
    assert runner.main(["claims-intake", "--scan-id", "test-failed"]) == 1


def test_a_changed_rule_pack_is_refused(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    cache = tmp_path / "rules"
    cache.mkdir()
    (cache / "java.yaml").write_text("rules: []\n")
    monkeypatch.setattr(runner, "WORK", tmp_path)

    class Body:
        def __enter__(self) -> Body:
            return self

        def __exit__(self, *a: object) -> None:
            return None

        def read(self) -> bytes:
            return b"rules: [changed]\n"

    monkeypatch.setattr(runner.urllib.request, "urlopen", lambda url, timeout: Body())
    with pytest.raises(ScanFailed, match="changed upstream"):
        runner.semgrep("claims-intake", tmp_path / "out.sarif", "java")


# ----------------------------------------------------------- scorecard compares sets


def test_scorecard_reports_found_missed_and_extra_as_sets(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    # A tree of its own, so a worked fix that removes the planted line does not change this test.
    monkeypatch.setattr(scorecard, "ROOT", tmp_path)
    folder = tmp_path / "estate/claims-intake/src/main/java/lab/keptcurrent/claims"
    folder.mkdir(parents=True)
    body = '    String sql = "SELECT * FROM claim WHERE member_id = \'" + memberId;\n'
    (folder / "ClaimRepository.java").write_text("class R {\n  void f(String memberId) {\n" + body + "  }\n}\n")
    (folder / "MemberKey.java").write_text('class K { Object d = MessageDigest.getInstance("MD5"); }\n')
    items = [
        {
            "id": "CI-01",
            "unit": "claims-intake",
            "type": "code",
            "class": "sql-injection",
            "file": "estate/claims-intake/src/main/java/lab/keptcurrent/claims/ClaimRepository.java",
            "anchor": 'String sql = "SELECT * FROM claim WHERE member_id = \'" + memberId',
        },
        {
            "id": "CI-08",
            "unit": "claims-intake",
            "type": "code",
            "class": "weak-hash",
            "file": "estate/claims-intake/src/main/java/lab/keptcurrent/claims/MemberKey.java",
            "anchor": 'MessageDigest.getInstance("MD5")',
        },
    ]
    span = scorecard.anchor_lines(items[0])
    assert span is not None
    lo, _ = span
    found = [
        Finding(
            "claims-intake", items[0]["file"], lo, "r", "sql-injection", "CWE-89", "high", "semgrep", "1", "t", "m"
        ),
        Finding("claims-intake", "estate/claims-intake/pom.xml", 1, "x", "other", "", "low", "semgrep", "1", "t", "m"),
    ]
    table = scorecard.score(items, found, {"claims-intake"})
    assert table["semgrep"]["sql-injection"].found == {"CI-01"}
    assert table["semgrep"]["weak-hash"].missed == {"CI-08"}
    assert table["semgrep"]["other"].extra == {"estate/claims-intake/pom.xml:1:x"}
