"""The prover for the other units reads each item's verdict from JUnit and TRX reports."""

from __future__ import annotations

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("prove_practice", ROOT / "scripts" / "prove_practice.py")
assert spec and spec.loader
prove = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prove)

JUNIT = """<testsuites><testsuite>
<testcase classname="tests.practice.test_practice" name="test_ae01_config_loader"/>
<testcase classname="tests.practice.test_practice" name="test_ae04_digest"><failure>no</failure></testcase>
<testcase classname="ProviderSync" name="PS-01 a file that cannot be moved"><error/></testcase>
</testsuite></testsuites>"""

TRX = """<TestRun xmlns="http://microsoft.com/schemas/VisualStudio/TeamTest/2010"><Results>
<UnitTestResult testName="RulesService.Tests.RuleStorePracticeTests.Rs01_RuleJson" outcome="Passed"/>
<UnitTestResult testName="RulesService.Tests.RuleStorePracticeTests.Rs02_Fingerprint" outcome="Failed"/>
</Results></TestRun>"""


def test_junit_and_trx_give_one_verdict_per_item(tmp_path: Path) -> None:
    (tmp_path / "j.xml").write_text(JUNIT)
    (tmp_path / "r.trx").write_text(TRX)
    results = prove.case_results([tmp_path / "j.xml", tmp_path / "r.trx"])
    assert prove.verdict(results, "ae01", "")["verdict"] == "PASS"
    assert prove.verdict(results, "ae04", "")["verdict"] == "FAIL"
    assert prove.verdict(results, "PS-01", "")["verdict"] == "FAIL"
    assert prove.verdict(results, "Rs01", "")["verdict"] == "PASS"
    assert prove.verdict(results, "Rs02", "")["verdict"] == "FAIL"


def test_an_item_with_no_test_in_the_report_cannot_run() -> None:
    assert prove.verdict({}, "ae09", "runner missing")["verdict"] == "CANNOT RUN"


def test_every_other_unit_code_item_is_covered() -> None:
    items = prove.unit_items()
    assert {i["unit"] for i in items} == set(prove.OTHER_UNITS)
    assert all(i["type"] == "code" for i in items)


def test_every_practice_dependency_is_covered() -> None:
    items = prove.dep_items()
    assert items
    assert all(i["type"] == "dependency" and i["kind"] == "practice" for i in items)
    assert len({i["id"] for i in items}) == len(items)
