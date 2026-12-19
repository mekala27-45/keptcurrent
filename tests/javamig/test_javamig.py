"""The Java migration lab: its summary and its guard that the move never lands on main."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from ops.javamig.__main__ import DEP_LINE, causes, summary_lines, surefire

ROOT = Path(__file__).resolve().parents[2]


def test_the_estate_unit_is_still_on_spring_boot_2_and_java_8() -> None:
    # The move runs on a copy. Its result closes practice items, so main keeps the old unit.
    pom = (ROOT / "estate" / "claims-intake" / "pom.xml").read_text(encoding="utf-8")
    assert "<version>2.5.6</version>" in pom
    assert "<java.version>1.8</java.version>" in pom


def test_the_hand_fixes_touch_no_practice_file() -> None:
    patch = (ROOT / "ops" / "javamig" / "hand-fixes.patch").read_text(encoding="utf-8")
    touched = {line[len("+++ b/"):] for line in patch.splitlines() if line.startswith("+++ b/")}
    assert touched == {
        "pom.xml",
        "src/main/resources/application.properties",
        "src/test/resources/application.properties",
        "src/test/resources/schema.sql",
    }
    items = yaml.safe_load((ROOT / "inventory" / "planted.yaml").read_text(encoding="utf-8"))["items"]
    practice_files = {i["file"] for i in items if i["kind"] == "practice" and i["unit"] == "claims-intake"}
    assert not {f"estate/claims-intake/{t}" for t in touched} & (practice_files - {"estate/claims-intake/pom.xml"})


def test_surefire_counts_and_names(tmp_path: Path) -> None:
    reports = tmp_path / "target" / "surefire-reports"
    reports.mkdir(parents=True)
    (reports / "TEST-a.xml").write_text(
        '<testsuite tests="3" failures="1" errors="0" skipped="1">'
        '<testcase classname="lab.A" name="ok"/>'
        '<testcase classname="lab.A" name="bad"><failure/></testcase>'
        '<testcase classname="lab.A" name="later"><skipped/></testcase>'
        "</testsuite>",
        encoding="utf-8",
    )
    got = surefire(tmp_path)
    assert (got["tests"], got["failures"], got["skipped"]) == (3, 1, 1)
    assert got["passed"] == ["A.ok"] and got["failed"] == ["A.bad"]


def test_causes_keep_order_and_drop_repeats(tmp_path: Path) -> None:
    log = tmp_path / "test.log"
    log.write_text("x\nCaused by: A: one\nCaused by: B: two\nCaused by: A: one\n", encoding="utf-8")
    assert causes(log) == ["A: one", "B: two"]


def test_dependency_lines_parse() -> None:
    m = DEP_LINE.match("   org.springframework:spring-web:jar:7.0.11:compile -- module spring.web")
    assert m and m.group(2) == "spring-web" and m.group(3) == "7.0.11"


def test_summary_lines_name_what_turned_green() -> None:
    tests: dict[str, Any] = {"tests": 1, "failures": 0, "errors": 0, "skipped": 0, "passed": ["T.a"], "failed": []}
    none: dict[str, Any] = {**tests, "passed": [], "failed": ["T.a"]}
    r: dict[str, Any] = {
        "recipe": "R", "recipes": "C", "plugin": "P",
        "before": {"jdk": "8", "exit": 0, "tests": tests, "practice": none, "dependencies": {"g:a": "1"}},
        "recipe_changed": ["pom.xml"],
        "recipe_only": {"jdk": "21", "exit": 1, "tests": none, "causes": ["X: y"]},
        "hand_fixed": ["schema.sql"],
        "after": {"runs": [{"jdk": "21", "exit": 0, "tests": tests}], "practice": tests, "dependencies": {"g:a": "2"}},
        "practice_now_passing": ["T.a"], "practice_now_failing": [],
    }
    text = "\n".join(summary_lines(r))
    assert "turns green: ['T.a']" in text
    assert "g:a: 1 -> 2" in text
    assert "cause: X: y" in text
