"""The owner lab checkers: they pass recorded evidence that is right and fail each kind of wrong."""

from __future__ import annotations

import copy
import importlib.util
import json
import shutil
import sys
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parents[2]
LABS = ROOT / "owner-labs"


def load(name: str, path: Path) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


check = load("owner_lab_check", LABS / "check.py")
make_data = load("owner_lab_data", LABS / "make_data.py")


def failed(results: list[tuple[str, bool, str]]) -> set[str]:
    return {name for name, ok, _ in results if not ok}


def write(tmp: Path, data: Any) -> Path:
    path = tmp / "evidence.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    return path


def test_data_files_match_the_generator(tmp_path: Path) -> None:
    make_data.main(tmp_path)
    for made in tmp_path.rglob("*.*"):
        committed = LABS / made.relative_to(tmp_path)
        assert committed.read_bytes() == made.read_bytes(), committed


# ---------------------------------------------------------------- integration services


def ssis_good() -> dict[str, Any]:
    rows, distinct = check.source_claims()
    err = ["Error: 0xC0202092 at Data Flow Task, Flat File Source: An error occurred while processing file"]
    return {
        "runs": [
            {"case": "good", "exit_code": 0, "stage_rows": rows, "target_rows": 0, "error_lines": []},
            {"case": "merge", "exit_code": 0, "stage_rows": rows, "target_rows": distinct, "error_lines": []},
            {"case": "merge", "exit_code": 0, "stage_rows": rows, "target_rows": distinct, "error_lines": []},
            {
                "case": "renamed",
                "exit_code": 1,
                "error_lines": err,
                "cause": "the source file header no longer has the column the package maps",
            },
            {
                "case": "toolong",
                "exit_code": 1,
                "error_lines": err,
                "cause": "one status value is too long for the staging column and was truncated",
            },
            {
                "case": "badtype",
                "exit_code": 1,
                "error_lines": err,
                "cause": "one amount has a letter in it so the conversion to decimal failed",
            },
        ]
    }


def test_integration_services_passes_good_evidence(tmp_path: Path) -> None:
    assert failed(check.check_integration_services(write(tmp_path, ssis_good()))) == set()


@pytest.mark.parametrize(
    ("index", "change", "name"),
    [
        (0, {"exit_code": 1}, "file to staging"),
        (0, {"stage_rows": 199}, "file to staging"),
        (2, {"target_rows": 400}, "merge"),
        (3, {"exit_code": 0}, "break: renamed"),
        (4, {"error_lines": []}, "break: toolong"),
        (5, {"cause": "it broke"}, "break: badtype"),
        (5, {"cause": "something went wrong somewhere in the package run"}, "break: badtype"),
    ],
)
def test_integration_services_fails_each_wrong(tmp_path: Path, index: int, change: dict[str, Any], name: str) -> None:
    ev = ssis_good()
    ev["runs"][index].update(change)
    assert failed(check.check_integration_services(write(tmp_path, ev))) == {name}


def test_integration_services_needs_two_merges(tmp_path: Path) -> None:
    ev = ssis_good()
    del ev["runs"][2]
    assert failed(check.check_integration_services(write(tmp_path, ev))) == {"merge"}


# ---------------------------------------------------------------- access


def test_access_starter_has_the_five_faults_and_fails_all_five(tmp_path: Path) -> None:
    starter = (LABS / "access" / "ClaimTools.bas").read_text(encoding="utf-8")
    for fault in ("Scripting.FileSystemObject", "On Error Resume Next", '"C:\\Users\\', "dbOpenSnapshot)", "As #1"):
        assert fault in starter, fault
    shutil.copy(LABS / "access" / "ClaimTools.bas", tmp_path / "ClaimTools.bas")
    (tmp_path / "references.txt").write_text("VBA\t4.2\tok\nAccess\t9.0\tok\nDAO\t12.0\tok\n", encoding="utf-8")
    runs = (
        "access\t16.0\nMarkPaid\tTrue\tPENDED\nMarkPaid again\tTrue\tPENDED\n"
        "ExportPended\t-1\t49\nExportPended again\t-1\t49\n"
    )
    (tmp_path / "runs.txt").write_text(runs, encoding="utf-8")
    assert failed(check.check_access(tmp_path)) == {"reference", "error handling", "path", "recordset", "file"}


def test_access_without_evidence_cannot_check(tmp_path: Path) -> None:
    with pytest.raises(check.NoEvidence):
        check.check_access(tmp_path)


# ---------------------------------------------------------------- kafka and pyspark


def kafka_good() -> dict[str, Any]:
    want = check.expected_events()
    return {
        "partitions": [
            {"partition": 0, "end_offset": 340},
            {"partition": 1, "end_offset": 330},
            {"partition": 2, "end_offset": 330},
        ],
        "consumers": [{"partition": p, "lag": "0"} for p in range(3)],
        "consumed": want["rows"],
        "job": {
            "rows": want["rows"],
            "distinct_claims": want["distinct"],
            "by_status": {s: {"count": v["count"], "amount": round(v["amount"], 2)} for s, v in want["by"].items()},
        },
    }


def test_kafka_passes_good_evidence(tmp_path: Path) -> None:
    assert failed(check.check_kafka_pyspark(write(tmp_path, kafka_good()))) == set()


@pytest.mark.parametrize(
    ("path", "value", "name"),
    [
        (("partitions",), [{"partition": 0, "end_offset": 1000}], "topic"),
        (("consumers", 1, "lag"), "12", "consumer group"),
        (("consumed",), 499, "consumed file"),
        (("job", "rows"), 501, "spark job"),
    ],
)
def test_kafka_fails_each_wrong(tmp_path: Path, path: tuple[Any, ...], value: Any, name: str) -> None:
    ev = copy.deepcopy(kafka_good())
    target: Any = ev
    for key in path[:-1]:
        target = target[key]
    target[path[-1]] = value
    assert name in failed(check.check_kafka_pyspark(write(tmp_path, ev)))


def test_kafka_amount_off_by_a_cent_fails(tmp_path: Path) -> None:
    ev = kafka_good()
    status = sorted(ev["job"]["by_status"])[0]
    ev["job"]["by_status"][status]["amount"] += 0.05
    assert failed(check.check_kafka_pyspark(write(tmp_path, ev))) == {"spark job"}


# ---------------------------------------------------------------- bitbucket


def bitbucket_good() -> dict[str, Any]:
    heads = {"main": "a" * 40, "answers": "b" * 40}
    return {
        "github": heads,
        "bitbucket": dict(heads),
        "pipeline_url": "https://bitbucket.org/someone/keptcurrent/pipelines/results/1",
        "result": "SUCCESSFUL",
    }


def test_bitbucket_passes_good_evidence(tmp_path: Path) -> None:
    assert failed(check.check_bitbucket(write(tmp_path, bitbucket_good()))) == set()


@pytest.mark.parametrize(
    ("key", "value", "name"),
    [
        ("bitbucket", {"main": "a" * 40}, "mirror"),
        ("bitbucket", {"main": "c" * 40, "answers": "b" * 40}, "mirror"),
        ("pipeline_url", "https://bitbucket.org/someone/keptcurrent", "pipeline address"),
        ("pipeline_url", "https://example.com/someone/keptcurrent/pipelines/results/1", "pipeline address"),
        ("result", "FAILED", "pipeline result"),
    ],
)
def test_bitbucket_fails_each_wrong(tmp_path: Path, key: str, value: Any, name: str) -> None:
    ev = bitbucket_good()
    ev[key] = value
    assert failed(check.check_bitbucket(write(tmp_path, ev))) == {name}


def test_cli_says_cannot_check_without_evidence(tmp_path: Path) -> None:
    assert check.main(["bitbucket", "--evidence", str(tmp_path / "none.json")]) == 2


def test_pipeline_and_compose_images_are_pinned() -> None:
    from core.gates import find_unpinned

    problems, pins = find_unpinned(ROOT)
    assert not problems
    for text in ((LABS / "kafka-pyspark" / "compose.yaml").read_text(), (ROOT / "bitbucket-pipelines.yml").read_text()):
        for line in text.splitlines():
            if line.strip().startswith("image:"):
                assert line.split("@")[1].strip() in pins
