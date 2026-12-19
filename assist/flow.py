"""Propose, dry run, approve, apply. Four separate steps, each with its own record and audit event.

- propose: build a small context for one finding, scan it, ask the provider for a patch and a test.
  Nothing is applied. The proposal id is a hash of the finding and the patch, so the same patch gets the
  same id and a second propose of it changes nothing.
- dry run: apply the patch in a throwaway worktree, run the tests and the rescan there, then remove the
  worktree. The working tree and every branch are untouched.
  Each dry run gets an evidence id bound to the base commit and the patch hash. A new dry run withdraws
  any approval, because the approval was given on the evidence it replaces.
- approve: a named person approves one proposal. The approval is bound to the patch hash, the base commit
  and the evidence id of the passing dry run it was given on.
- apply: only an approved proposal whose latest dry run passed, on the same base and patch, and whose
  approval names that same dry run. It makes one local branch with one commit. Applying twice is a no op.
  It never pushes and never merges.
"""

from __future__ import annotations

import contextlib
import hashlib
import json
import shlex
import subprocess
import tempfile
from collections.abc import Iterator
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Protocol

from assist import audit, guard

ASSISTANT = "assistant"


class Refused(Exception):
    """A step that the guardrails stop. Nothing changed."""


@dataclass(frozen=True)
class Finding:
    id: str
    rule: str
    file: str
    line: int
    message: str
    tests: str  # command that runs the unit's tests
    rescan: str  # command that exits non zero while the finding is still there


@dataclass(frozen=True)
class Patch:
    diff: str
    rationale: str


class Provider(Protocol):
    name: str

    def propose(self, context: str) -> Patch: ...


@dataclass
class Proposal:
    id: str
    finding: Finding
    patch: Patch
    patch_sha256: str
    base: str
    provider: str
    dry_run: dict[str, Any] = field(default_factory=dict)
    approval: dict[str, Any] = field(default_factory=dict)
    applied: dict[str, Any] = field(default_factory=dict)


def _git(repo: Path, *args: str, check: bool = True) -> str:
    return subprocess.run(["git", "-C", str(repo), *args], check=check, capture_output=True, text=True).stdout.strip()


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def _evidence(result: dict[str, Any]) -> str:
    """An id for one dry run: base, patch hash, the three checks and when it ran."""
    keys = ("base", "patch_sha256", "applied", "tests_passed", "rescan_clean", "passed", "at")
    return _sha(json.dumps({k: result.get(k) for k in keys}, sort_keys=True))


class Desk:
    """One repository, one work folder for proposals and one audit log."""

    def __init__(self, repo: Path, work: Path) -> None:
        self.repo = repo
        self.work = work
        self.log = work / "audit.jsonl"

    # storage
    def _path(self, pid: str) -> Path:
        return self.work / "proposals" / f"{pid}.json"

    def load(self, pid: str) -> Proposal:
        data = json.loads(self._path(pid).read_text(encoding="utf-8"))
        return Proposal(
            id=data["id"],
            finding=Finding(**data["finding"]),
            patch=Patch(**data["patch"]),
            patch_sha256=data["patch_sha256"],
            base=data["base"],
            provider=data["provider"],
            dry_run=data["dry_run"],
            approval=data["approval"],
            applied=data["applied"],
        )

    def save(self, p: Proposal) -> None:
        self._path(p.id).parent.mkdir(parents=True, exist_ok=True)
        self._path(p.id).write_text(json.dumps(asdict(p), indent=2, sort_keys=True) + "\n", encoding="utf-8")

    def _event(self, event: str, actor: str, p: Proposal | None, finding: str, outcome: str, **extra: Any) -> None:
        fields: dict[str, Any] = {"finding": finding, "outcome": outcome, **extra}
        if p is not None:
            fields |= {"proposal": p.id, "patch_sha256": p.patch_sha256}
        audit.record(self.log, event, actor, **fields)

    # step 1
    def context(self, f: Finding, window: int = 20) -> str:
        lines = (self.repo / f.file).read_text(encoding="utf-8").splitlines()
        lo, hi = max(f.line - window, 1), min(f.line + window, len(lines))
        excerpt = "\n".join(f"{n:>5} {lines[n - 1]}" for n in range(lo, hi + 1))
        return (
            f"Finding {f.id}: {f.rule} at {f.file}:{f.line}\n{f.message}\n\n"
            f"--- {f.file} lines {lo} to {hi}\n{excerpt}\n\n"
            f"Tests run with: {f.tests}\nRescan runs: {f.rescan}\n"
            "Return a unified diff that fixes the finding and adds or changes a test that fails before the fix.\n"
        )

    def propose(self, f: Finding, provider: Provider) -> Proposal:
        ctx = self.context(f)
        hits = guard.scan(ctx)
        if hits:
            self._event("propose", ASSISTANT, None, f.id, "blocked", reason="context scan", hits=hits)
            raise Refused(
                f"The context for {f.id} holds {len(hits)} sensitive item(s): {', '.join(hits)}. Nothing was sent."
            )
        patch = provider.propose(ctx)
        patch_hits = guard.scan(patch.diff)
        if patch_hits:
            self._event("propose", ASSISTANT, None, f.id, "blocked", reason="patch scan", hits=patch_hits)
            raise Refused(f"The proposed patch for {f.id} holds sensitive item(s): {', '.join(patch_hits)}. Dropped.")
        sha = _sha(patch.diff)
        pid = _sha(f.id + sha)[:12]
        if self._path(pid).exists():
            existing = self.load(pid)
            self._event("propose", ASSISTANT, existing, f.id, "already proposed")
            return existing
        p = Proposal(pid, f, patch, sha, _git(self.repo, "rev-parse", "HEAD"), provider.name)
        self.save(p)
        self._event("propose", ASSISTANT, p, f.id, "proposed", provider=provider.name, context_sha256=_sha(ctx))
        return p

    def _evidence_problem(self, p: Proposal) -> str:
        """Why the stored dry run is not current passing evidence for this patch and base, or empty."""
        d = p.dry_run
        if not d.get("passed"):
            return "the latest dry run did not pass" if d else "no dry run"
        if d.get("evidence") != _evidence(d):
            return "the dry run record was changed"
        if d.get("patch_sha256") != _sha(p.patch.diff) or p.patch_sha256 != _sha(p.patch.diff):
            return "the patch changed after the dry run"
        if d.get("base") != p.base:
            return "the base commit changed after the dry run"
        if not _git(self.repo, "rev-parse", "--verify", "--quiet", f"{p.base}^{{commit}}", check=False):
            return "the base commit is not in the repository"
        return ""

    # step 2
    @contextlib.contextmanager
    def _worktree(self, base: str) -> Iterator[Path]:
        with tempfile.TemporaryDirectory(prefix="kc-assist-") as tmp:
            tree = Path(tmp) / "tree"
            _git(self.repo, "worktree", "add", "--detach", str(tree), base)
            try:
                yield tree
            finally:
                _git(self.repo, "worktree", "remove", "--force", str(tree), check=False)

    @staticmethod
    def _run(tree: Path, command: str) -> tuple[int, str]:
        done = subprocess.run(shlex.split(command), cwd=tree, capture_output=True, text=True, timeout=900)
        return done.returncode, (done.stdout + done.stderr)[-2000:]

    def dry_run(self, pid: str) -> Proposal:
        p = self.load(pid)
        if p.approval:
            withdrawn = p.approval
            p.approval = {}
            self.save(p)
            self._event(
                "approve",
                ASSISTANT,
                p,
                p.finding.id,
                "withdrawn",
                reason="a new dry run replaces the evidence it was given on",
                was_by=withdrawn.get("by", ""),
            )
        result: dict[str, Any] = {
            "applied": False,
            "tests_passed": False,
            "rescan_clean": False,
            "base": p.base,
            "patch_sha256": _sha(p.patch.diff),
        }
        with self._worktree(p.base) as tree:
            patch_file = tree.parent / "patch.diff"
            patch_file.write_text(p.patch.diff, encoding="utf-8")
            check = subprocess.run(
                ["git", "-C", str(tree), "apply", "--check", str(patch_file)], capture_output=True, text=True
            )
            if check.returncode == 0:
                _git(tree, "apply", str(patch_file))
                result["applied"] = True
                code, out = self._run(tree, p.finding.tests)
                result["tests_passed"], result["tests_tail"] = code == 0, out
                code, out = self._run(tree, p.finding.rescan)
                result["rescan_clean"], result["rescan_tail"] = code == 0, out
            else:
                result["apply_error"] = check.stderr.strip()
        result["passed"] = result["applied"] and result["tests_passed"] and result["rescan_clean"]
        result["at"] = datetime.now(UTC).isoformat(timespec="microseconds")
        result["evidence"] = _evidence(result)
        p.dry_run = result
        self.save(p)
        outcome = "passed" if result["passed"] else "failed"
        reasons = [k for k in ("applied", "tests_passed", "rescan_clean") if not result[k]]
        self._event(
            "dry run",
            ASSISTANT,
            p,
            p.finding.id,
            outcome,
            failed_checks=reasons,
            evidence=result["evidence"],
            base=p.base,
        )
        return p

    # step 3
    def approve(self, pid: str, approver: str) -> Proposal:
        p = self.load(pid)
        if not approver.strip() or approver.strip().lower() == ASSISTANT:
            self._event("approve", approver or "unknown", p, p.finding.id, "refused", reason="approver is not a person")
            raise Refused("A named person approves. The assistant cannot approve its own proposal.")
        problem = self._evidence_problem(p)
        if problem:
            self._event("approve", approver, p, p.finding.id, "refused", reason=problem)
            raise Refused(
                f"Proposal {pid} has no passing dry run for this patch and base ({problem}). Run the dry run first."
            )
        p.approval = {
            "by": approver,
            "patch_sha256": p.patch_sha256,
            "base": p.base,
            "evidence": p.dry_run["evidence"],
        }
        self.save(p)
        self._event("approve", approver, p, p.finding.id, "approved", evidence=p.dry_run["evidence"])
        return p

    # step 4
    def apply(self, pid: str) -> Proposal:
        p = self.load(pid)
        if not p.approval:
            self._event("apply", ASSISTANT, p, p.finding.id, "refused", reason="not approved")
            raise Refused(f"Proposal {pid} is not approved. Nothing was applied.")
        if p.approval.get("patch_sha256") != _sha(p.patch.diff):
            self._event("apply", ASSISTANT, p, p.finding.id, "refused", reason="patch changed after approval")
            raise Refused(f"The patch for {pid} changed after it was approved. Approve it again.")
        problem = self._evidence_problem(p)
        if not problem and p.approval.get("evidence") != p.dry_run["evidence"]:
            problem = "the approval was given on an earlier dry run"
        if not problem and p.approval.get("base") != p.base:
            problem = "the approval names another base commit"
        if problem:
            self._event("apply", ASSISTANT, p, p.finding.id, "refused", reason=problem)
            raise Refused(f"Proposal {pid} cannot be applied: {problem}. Run the dry run and approve it again.")
        branch = f"assist/{p.finding.id.lower()}-{pid}"
        if _git(self.repo, "branch", "--list", branch):
            self._event("apply", ASSISTANT, p, p.finding.id, "already applied", branch=branch)
            return p
        with self._worktree(p.base) as tree:
            patch_file = tree.parent / "patch.diff"
            patch_file.write_text(p.patch.diff, encoding="utf-8")
            _git(tree, "apply", str(patch_file))
            _git(tree, "add", "-A")
            message = (
                f"fix {p.finding.id} ({p.finding.rule}) from an assisted proposal\n\n{p.patch.rationale}\n\n"
                f"Assist-Proposal: {pid}\nApproved-by: {p.approval['by']}\n"
            )
            _git(tree, "commit", "-q", "-m", message)
            commit = _git(tree, "rev-parse", "HEAD")
            _git(self.repo, "branch", branch, commit)
        p.applied = {"branch": branch, "commit": commit}
        self.save(p)
        self._event("apply", ASSISTANT, p, p.finding.id, "applied", branch=branch, commit=commit)
        return p
