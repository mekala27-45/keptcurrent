"""CodeQL is scored against the planted inventory, split by unit folder, and a scan that did not run fails."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from scan import codeql_score

CLAIMS = "estate/claims-intake/src/main/java/lab/keptcurrent/claims/ClaimRepository.java"
REMIT = "estate/remit-batch/src/main/java/lab/keptcurrent/remit/Archiver.java"


def sarif(results: list[tuple[str, str, int, str]]) -> dict[str, object]:
    rules = {
        "java/sql-injection": "external/cwe/cwe-089",
        "java/command-line-injection": "external/cwe/cwe-078",
        "java/unused-format-argument": "maintainability",
    }
    return {
        "version": "2.1.0",
        "runs": [
            {
                "tool": {
                    "driver": {
                        "name": "CodeQL",
                        "rules": [
                            {"id": r, "properties": {"tags": [t], "security-severity": "8.8"}} for r, t in rules.items()
                        ],
                    }
                },
                "results": [
                    {
                        "ruleId": rule,
                        "message": {"text": msg},
                        "locations": [
                            {"physicalLocation": {"artifactLocation": {"uri": f}, "region": {"startLine": line}}}
                        ],
                    }
                    for rule, f, line, msg in results
                ],
            }
        ],
    }


def write(tmp_path: Path, results: list[tuple[str, str, int, str]]) -> Path:
    path = tmp_path / "java.sarif"
    path.write_text(json.dumps(sarif(results)), encoding="utf-8")
    return path


def test_found_missed_and_other_results(tmp_path: Path) -> None:
    path = write(
        tmp_path,
        [
            ("java/sql-injection", CLAIMS, 40, "query built from user input"),
            ("java/command-line-injection", REMIT, 11, "command built from user input"),
            ("java/unused-format-argument", REMIT, 3, "unused"),
        ],
    )
    items = codeql_score.in_tree(codeql_score.load_items(), codeql_score.UNITS)
    body = codeql_score.score(items, codeql_score.read_units(path))
    assert body["found"] == ["CI-02", "RB-07"]
    assert "CI-02" not in body["missed"] and "EA-01" in body["missed"]
    assert body["extra"] == [f"{REMIT}:3:java/unused-format-argument"]


def test_results_go_to_their_own_unit(tmp_path: Path) -> None:
    path = write(tmp_path, [("java/sql-injection", CLAIMS, 40, "q")])
    assert {f.unit for f in codeql_score.read_units(path)} == {"claims-intake"}


def test_worked_fixes_are_not_counted_as_missed() -> None:
    items = codeql_score.in_tree(codeql_score.load_items(), codeql_score.UNITS)
    ids = {i["id"] for i in items}
    assert "CI-01" not in ids and "CI-02" in ids


@pytest.mark.parametrize("files", [0, 2])
def test_a_scan_that_did_not_run_fails(tmp_path: Path, files: int) -> None:
    for n in range(files):
        write(tmp_path, []).rename(tmp_path / f"{n}.sarif")
    assert codeql_score.main([str(tmp_path)]) == 1
