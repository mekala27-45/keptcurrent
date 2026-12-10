"""The SQL lab against a live server: each worked tuning keeps the result and cuts the reads.

Runs when KC_SQL_CONN names a server with the kclab database built
(python -m ops.sqltools.measure build). Skipped otherwise.
"""

from __future__ import annotations

import os
from pathlib import Path

import pytest

from ops.sqltools import measure

pytestmark = pytest.mark.skipif(not os.environ.get("KC_SQL_CONN"), reason="no SQL Server named by KC_SQL_CONN")


@pytest.fixture(scope="module")
def cur():  # type: ignore[no-untyped-def]
    conn = measure.connect()
    yield conn.cursor()
    conn.close()


@pytest.mark.parametrize("tid", ["S01", "S02", "S03"])
def test_each_worked_tuning_keeps_the_result_and_cuts_the_reads(cur, tid: str, tmp_path: Path) -> None:  # type: ignore[no-untyped-def]
    result = measure.run_tuning(cur, tid, measure.load_tunings()[tid], tmp_path)
    assert result["kept_result"], result
    assert result["after"]["reads"] < result["before"]["reads"]
    assert result["improved"], result


@pytest.mark.parametrize("tid", ["S08", "S10"])
def test_the_planted_correctness_faults_fail_their_check(cur, tid: str) -> None:  # type: ignore[no-untyped-def]
    spec = measure.load_tunings()[tid]
    try:
        assert measure.check_side(cur, spec["before"])["ok"] is False
    finally:
        for teardown in spec.get("teardown", []):
            measure.execute_file(cur, measure.resolve(teardown))


def test_the_server_holds_enough_rows_for_plans_to_matter(cur) -> None:  # type: ignore[no-untyped-def]
    facts = measure.server_facts(cur)
    assert facts["claims"] >= 400000 and facts["payments"] >= 350000
