"""The practice folder keeps its promises: no answers on main, a time per drill, checkers that fail what is wrong."""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
PRACTICE = ROOT / "practice"
WRONG = ROOT / "tests" / "fixtures" / "practice" / "wrong"
DRILLS = sorted(p for g in ("powershell", "python", "sql") for p in (PRACTICE / g).glob("*-*") if p.is_dir())


def test_the_drill_counts_match_the_plan() -> None:
    counts = {g: len([d for d in DRILLS if d.parent.name == g]) for g in ("powershell", "python", "sql")}
    assert counts == {"powershell": 15, "python": 10, "sql": 12}


def test_twenty_scenario_cards_each_with_five_checks() -> None:
    cards = sorted((PRACTICE / "scenarios").glob("SC*.md"))
    assert len(cards) == 20
    for card in cards:
        steps = re.findall(r"^\d\. ", card.read_text(encoding="utf-8"), flags=re.M)
        assert len(steps) == 5, card.name


@pytest.mark.parametrize("folder", DRILLS, ids=lambda p: p.name)
def test_every_drill_states_a_time_and_has_a_wrong_answer(folder: Path) -> None:
    readme = (folder / "README.md").read_text(encoding="utf-8")
    assert re.search(r"about \d+ minutes", readme)
    assert any((WRONG / folder.parent.name / folder.name).iterdir())


def test_no_reference_answer_sits_on_main() -> None:
    assert not list(PRACTICE.rglob("*.answer*"))
    for spec in PRACTICE.glob("sql/*/expected.yaml"):
        data = yaml.safe_load(spec.read_text(encoding="utf-8"))
        assert set(data) <= {"id", "ordered", "expected_rows", "expected_sha256", "plan_includes", "forbid"}


def run_check(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(PRACTICE / "check.py"), *args], cwd=ROOT, capture_output=True, text=True, check=False
    )


PYTHON_DRILLS = [d for d in DRILLS if d.parent.name == "python"]


@pytest.mark.planted
@pytest.mark.parametrize("folder", PYTHON_DRILLS, ids=lambda p: p.name)
def test_python_checkers_fail_the_starter_and_the_wrong_answer(folder: Path) -> None:
    item = folder.name.split("-")[0]
    name = "test_solution.py" if item == "PY07" else "solution.py"
    assert run_check(item).returncode == 1
    wrong = run_check(item, "--solution", str(WRONG / "python" / folder.name / name))
    assert wrong.returncode == 1, wrong.stdout


def test_a_failing_check_never_prints_the_expected_value() -> None:
    out = run_check("PY08", "--solution", str(WRONG / "python" / "PY08-sum-per-group" / "solution.py")).stdout
    assert "Decimal(" not in out and "10.75" not in out


def test_the_checker_lists_every_item() -> None:
    out = run_check("--list").stdout
    for d in DRILLS:
        assert d.name.split("-")[0] in out
    assert "CI-07" in out and "RB-11" in out
