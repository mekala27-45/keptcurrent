"""Cassette runs of the assist flow: a good patch, a wrong patch caught by a test, a patch that fails the
rescan, a blocked secret in the context and in a patch. Plus the guardrails: no apply without approval, an
approval bound to the patch, idempotent steps, and an audit chain that shows tampering."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from assist import audit, guard
from assist.flow import Desk, Finding, Refused
from assist.providers import Cassette

FIXTURE = Path("tests/fixtures/assist")
PY = sys.executable


@pytest.fixture
def desk(tmp_path: Path) -> Desk:
    repo = tmp_path / "repo"
    shutil.copytree(FIXTURE / "repo", repo)
    git = ["git", "-C", str(repo), "-c", "user.name=Lab", "-c", "user.email=lab@example.com"]
    planted = guard.planted_values()[-1]  # PS-04, a fake listed in inventory/fake-credentials.yaml
    settings = repo / "settings.py"
    settings.write_text(settings.read_text().replace("PLANTED", planted))
    subprocess.run(["git", "init", "-q", "-b", "main", str(repo)], check=True)
    subprocess.run([*git, "add", "-A"], check=True)
    subprocess.run([*git, "commit", "-qm", "generated lab repo"], check=True)
    subprocess.run(["git", "-C", str(repo), "config", "user.name", "Lab"], check=True)
    subprocess.run(["git", "-C", str(repo), "config", "user.email", "lab@example.com"], check=True)
    return Desk(repo, tmp_path / "work")


YAML_FINDING = Finding(
    id="AS-01",
    rule="python.lang.security.unsafe-yaml-load",
    file="loader.py",
    line=7,
    message="yaml.load with the full Loader builds any object a tag names.",
    tests=f"{PY} -m pytest -q -p no:cacheprovider test_loader.py",
    rescan=f"{PY} rescan.py",
)


def cassette(name: str) -> Cassette:
    return Cassette(FIXTURE / "cassettes" / f"{name}.json")


def events(d: Desk) -> list[tuple[str, str]]:
    return [(e["event"], e["outcome"]) for e in audit.read(d.log)]


def test_good_patch_goes_through_all_four_steps(desk: Desk) -> None:
    head = subprocess.run(["git", "-C", str(desk.repo), "rev-parse", "HEAD"], capture_output=True, text=True).stdout
    p = desk.propose(YAML_FINDING, cassette("good"))
    assert desk.dry_run(p.id).dry_run["passed"] is True
    assert (
        subprocess.run(["git", "-C", str(desk.repo), "status", "--porcelain"], capture_output=True, text=True).stdout
        == ""
    )
    desk.approve(p.id, "Ajay Mekala")
    applied = desk.apply(p.id).applied
    assert applied["branch"] == f"assist/as-01-{p.id}"
    log = subprocess.run(
        ["git", "-C", str(desk.repo), "log", "-1", "--format=%B", applied["branch"]], capture_output=True, text=True
    ).stdout
    assert f"Assist-Proposal: {p.id}" in log and "Approved-by: Ajay Mekala" in log
    now = subprocess.run(["git", "-C", str(desk.repo), "rev-parse", "HEAD"], capture_output=True, text=True).stdout
    assert now == head, "apply makes a branch; it never moves the current branch"
    assert events(desk) == [
        ("propose", "proposed"),
        ("dry run", "passed"),
        ("approve", "approved"),
        ("apply", "applied"),
    ]
    assert audit.verify(desk.log) == []


def test_every_step_is_idempotent(desk: Desk) -> None:
    p = desk.propose(YAML_FINDING, cassette("good"))
    assert desk.propose(YAML_FINDING, cassette("good")).id == p.id
    desk.dry_run(p.id)
    desk.approve(p.id, "Ajay Mekala")
    first = desk.apply(p.id).applied
    assert desk.apply(p.id).applied == first
    branches = subprocess.run(
        ["git", "-C", str(desk.repo), "branch", "--list", "assist/*"], capture_output=True, text=True
    )
    assert len(branches.stdout.splitlines()) == 1
    assert ("propose", "already proposed") in events(desk) and ("apply", "already applied") in events(desk)


def test_wrong_patch_is_caught_by_a_test(desk: Desk) -> None:
    p = desk.dry_run(desk.propose(YAML_FINDING, cassette("wrong")).id)
    assert p.dry_run["applied"] and not p.dry_run["tests_passed"]
    with pytest.raises(Refused, match="no passing dry run"):
        desk.approve(p.id, "Ajay Mekala")
    assert events(desk)[-2:] == [("dry run", "failed"), ("approve", "refused")]


def test_patch_that_keeps_the_finding_fails_the_rescan(desk: Desk) -> None:
    p = desk.dry_run(desk.propose(YAML_FINDING, cassette("rescan_fail")).id)
    assert p.dry_run["tests_passed"] and not p.dry_run["rescan_clean"]
    assert "yaml.load without SafeLoader" in p.dry_run["rescan_tail"]


def test_secret_in_the_context_blocks_before_any_call(desk: Desk) -> None:
    finding = Finding("AS-02", "hardcoded-password", "settings.py", 5, "A password in source.", "true", "true")
    provider = cassette("good")
    with pytest.raises(Refused, match="planted fake credential"):
        desk.propose(finding, provider)
    assert provider.calls == [], "the provider must never see a context that failed the scan"
    blocked = audit.read(desk.log)[-1]
    assert blocked["outcome"] == "blocked" and guard.planted_values()[-1] not in json.dumps(blocked)


def test_secret_in_a_patch_is_dropped(desk: Desk, tmp_path: Path) -> None:
    good = json.loads((FIXTURE / "cassettes" / "good.json").read_text())
    good["diff"] += f'+FALLBACK_PASSWORD = "{guard.planted_values()[3]}"\n'
    leaky = tmp_path / "leaky.json"
    leaky.write_text(json.dumps(good))
    with pytest.raises(Refused, match="proposed patch"):
        desk.propose(YAML_FINDING, Cassette(leaky))
    assert not (desk.work / "proposals").exists()


def test_no_apply_without_approval_and_no_self_approval(desk: Desk) -> None:
    p = desk.dry_run(desk.propose(YAML_FINDING, cassette("good")).id)
    with pytest.raises(Refused, match="not approved"):
        desk.apply(p.id)
    with pytest.raises(Refused, match="cannot approve its own"):
        desk.approve(p.id, "assistant")


def test_approval_is_bound_to_the_patch(desk: Desk) -> None:
    p = desk.dry_run(desk.propose(YAML_FINDING, cassette("good")).id)
    desk.approve(p.id, "Ajay Mekala")
    stored = desk._path(p.id)
    data = json.loads(stored.read_text())
    data["patch"]["diff"] += "\n# a line slipped in after approval\n"
    stored.write_text(json.dumps(data))
    with pytest.raises(Refused, match="changed after it was approved"):
        desk.apply(p.id)


def test_audit_chain_shows_an_edit(desk: Desk) -> None:
    p = desk.propose(YAML_FINDING, cassette("good"))
    desk.dry_run(p.id)
    lines = desk.log.read_text().splitlines()
    lines[0] = lines[0].replace('"proposed"', '"approved"')
    desk.log.write_text("\n".join(lines) + "\n")
    assert audit.verify(desk.log) == ["line 2: does not follow line 1"]


def _store(desk: Desk, pid: str, change: dict[str, object]) -> None:
    stored = desk._path(pid)
    data = json.loads(stored.read_text())
    for key, value in change.items():
        section, _, name = key.partition(".")
        if name:
            data[section][name] = value
        else:
            data[section] = value
    stored.write_text(json.dumps(data))


FAILS = f'{PY} -c "raise SystemExit(1)"'


def test_a_failed_rerun_withdraws_the_approval(desk: Desk) -> None:
    p = desk.dry_run(desk.propose(YAML_FINDING, cassette("good")).id)
    desk.approve(p.id, "Ajay Mekala")
    _store(desk, p.id, {"finding.tests": FAILS})  # the tests start failing after the approval
    assert desk.dry_run(p.id).dry_run["passed"] is False
    assert desk.load(p.id).approval == {}
    with pytest.raises(Refused, match="not approved"):
        desk.apply(p.id)
    assert ("approve", "withdrawn") in events(desk)
    assert not subprocess.run(
        ["git", "-C", str(desk.repo), "branch", "--list", "assist/*"], capture_output=True, text=True
    ).stdout.strip()


def test_a_stale_approval_put_back_is_refused(desk: Desk) -> None:
    p = desk.dry_run(desk.propose(YAML_FINDING, cassette("good")).id)
    stale = desk.approve(p.id, "Ajay Mekala").approval
    _store(desk, p.id, {"finding.tests": FAILS})
    desk.dry_run(p.id)
    _store(desk, p.id, {"approval": stale})  # someone copies the old approval back
    with pytest.raises(Refused, match="latest dry run did not pass"):
        desk.apply(p.id)


def test_a_passing_rerun_needs_a_new_approval(desk: Desk) -> None:
    p = desk.dry_run(desk.propose(YAML_FINDING, cassette("good")).id)
    stale = desk.approve(p.id, "Ajay Mekala").approval
    desk.dry_run(p.id)
    _store(desk, p.id, {"approval": stale})
    with pytest.raises(Refused, match="earlier dry run"):
        desk.apply(p.id)
    desk.approve(p.id, "Ajay Mekala")
    assert desk.apply(p.id).applied["branch"].startswith("assist/as-01-")


def test_evidence_is_bound_to_the_base_commit(desk: Desk) -> None:
    p = desk.dry_run(desk.propose(YAML_FINDING, cassette("good")).id)
    desk.approve(p.id, "Ajay Mekala")
    git = ["git", "-C", str(desk.repo)]
    (desk.repo / "notes.txt").write_text("a later change\n")
    subprocess.run([*git, "add", "-A"], check=True)
    subprocess.run([*git, "commit", "-qm", "later"], check=True)
    later = subprocess.run([*git, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    _store(desk, p.id, {"base": later})
    with pytest.raises(Refused, match="base commit changed"):
        desk.apply(p.id)


def test_an_edited_dry_run_record_is_refused(desk: Desk) -> None:
    p = desk.dry_run(desk.propose(YAML_FINDING, cassette("wrong")).id)
    assert p.dry_run["passed"] is False
    _store(desk, p.id, {"dry_run.passed": True, "dry_run.tests_passed": True})
    with pytest.raises(Refused, match="dry run record was changed"):
        desk.approve(p.id, "Ajay Mekala")


def test_the_chain_alone_misses_tail_changes_and_a_checkpoint_catches_them(desk: Desk) -> None:
    p = desk.propose(YAML_FINDING, cassette("good"))
    desk.dry_run(p.id)
    trusted = audit.checkpoint(desk.log)
    original = desk.log.read_text()
    lines = original.splitlines()

    edited = [*lines[:-1], lines[-1].replace('"passed"', '"failed"')]
    desk.log.write_text("\n".join(edited) + "\n")
    assert audit.verify(desk.log) == []  # the boundary: a chain cannot see its own last line change
    assert audit.verify(desk.log, trusted) == [f"line {len(lines)}: does not match the checkpoint"]

    desk.log.write_text("\n".join(lines[:-1]) + "\n")
    assert audit.verify(desk.log) == []  # nor lines cut from the end
    assert audit.verify(desk.log, trusted) == [
        f"log has {len(lines) - 1} lines, the checkpoint was taken at {len(lines)}"
    ]

    desk.log.write_text(original)
    assert audit.verify(desk.log, trusted) == []
