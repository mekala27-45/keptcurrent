"""Write the issue for a unit that changed, and open it once.

Only the issues and labels endpoints are used. The job never opens a pull request, never
pushes a branch and never closes an issue. A person reads the issue and starts the fix.

One open issue per unit: when an open nightly issue for the unit already exists, tonight's
changes go on it as a comment, and a second run on the same night adds nothing.
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from typing import Any, Protocol

from ops.nightly.night import UnitChange

LABEL = "nightly"
ROWS = 25


class Client(Protocol):
    def open_issues(self, label: str) -> list[dict[str, Any]]: ...
    def comments(self, number: int) -> list[dict[str, Any]]: ...
    def ensure_label(self, label: str) -> None: ...
    def create_issue(self, title: str, body: str, label: str) -> int: ...
    def add_comment(self, number: int, body: str) -> None: ...


def unit_marker(unit: str) -> str:
    return f"<!-- keptcurrent-nightly unit={unit} -->"


def night_marker(unit: str, as_of: str) -> str:
    return f"<!-- keptcurrent-nightly unit={unit} night={as_of} -->"


def title(unit: str, as_of: str) -> str:
    return f"nightly: {unit} changed on {as_of}"


def _rows(ids: list[str], findings: dict[str, Any], kind: str) -> list[str]:
    lines = ["| Finding | Severity | Where | Age | Grace | Known exploited |", "| --- | --- | --- | --- | --- | --- |"]
    for fid in ids[:ROWS]:
        f = findings[fid]
        where = f"{f['package']} {f['version']}" if f["package"] else f"{f['file']}:{f['line']}"
        kev = ", ".join(f["known_exploited"]) or "no"
        lines.append(f"| `{fid}` | {f['severity']} | {where} | {f['age_days']} days | {f['grace_days']} days | {kev} |")
    if len(ids) > ROWS:
        lines.append(f"\n{len(ids) - ROWS} more {kind} are in the nightly snapshot of this run.")
    return lines


def body(change: UnitChange, tonight: dict[str, Any], last_as_of: str, run_url: str) -> str:
    findings = tonight["findings"]
    parts = [
        night_marker(change.unit, tonight["as_of"]),
        f"On {tonight['as_of']} the nightly job found changes in `{change.unit}` since {last_as_of}.",
        "",
        f"- New findings: {len(change.new)}",
        f"- Crossed their grace period: {len(change.crossed_grace)}",
        f"- Newly on the known exploited list: {len(change.newly_known_exploited)}",
        "",
    ]
    for heading, ids, kind in (
        ("New findings", change.new, "new findings"),
        ("Crossed the grace period", change.crossed_grace, "findings past grace"),
        ("Newly on the known exploited list", change.newly_known_exploited, "listed findings"),
    ):
        if ids:
            parts += [f"### {heading}", "", *_rows(ids, findings, kind), ""]
    parts += [
        f"Run: {run_url}" if run_url else "Run: local",
        f"Known exploited catalog: {tonight['kev_catalog'] or 'not read'}",
        "",
        "This job does not start a fix. A person reads this issue and starts one on a branch.",
        "Practice lab. Generated data. The estate is insecure on purpose.",
    ]
    return "\n".join(parts) + "\n"


def report(
    client: Client, changes: list[UnitChange], tonight: dict[str, Any], last_as_of: str, run_url: str
) -> list[str]:
    """Open or comment once per changed unit. Returns one log line per unit."""
    if not changes:
        return []
    client.ensure_label(LABEL)
    existing = client.open_issues(LABEL)
    log: list[str] = []
    for change in changes:
        text = body(change, tonight, last_as_of, run_url)
        mine = [i for i in existing if unit_marker(change.unit) in (i.get("body") or "")]
        if not mine:
            head = unit_marker(change.unit) + "\n"
            number = client.create_issue(title(change.unit, tonight["as_of"]), head + text, LABEL)
            log.append(f"{change.unit}: opened issue {number}")
            continue
        number = int(mine[0]["number"])
        tonight_mark = night_marker(change.unit, tonight["as_of"])
        seen = [mine[0].get("body") or ""] + [c.get("body") or "" for c in client.comments(number)]
        if any(tonight_mark in s for s in seen):
            log.append(f"{change.unit}: issue {number} already has tonight's changes")
            continue
        client.add_comment(number, text)
        log.append(f"{change.unit}: added tonight's changes to issue {number}")
    return log


class GitHub:
    """The issues and labels endpoints of one repository, with the workflow token."""

    def __init__(self, repo: str, token: str, api: str = "https://api.github.com") -> None:
        self.base = f"{api}/repos/{repo}"
        self.token = token

    @classmethod
    def from_env(cls) -> GitHub:
        return cls(
            os.environ["GITHUB_REPOSITORY"],
            os.environ["GITHUB_TOKEN"],
            os.environ.get("GITHUB_API_URL") or "https://api.github.com",
        )

    def _call(self, method: str, path: str, data: dict[str, Any] | None = None) -> Any:
        req = urllib.request.Request(
            self.base + path,
            method=method,
            data=json.dumps(data).encode() if data is not None else None,
            headers={
                "Authorization": f"Bearer {self.token}",
                "Accept": "application/vnd.github+json",
                "X-GitHub-Api-Version": "2022-11-28",
            },
        )
        with urllib.request.urlopen(req, timeout=60) as r:
            raw = r.read()
        return json.loads(raw) if raw else None

    def open_issues(self, label: str) -> list[dict[str, Any]]:
        out: list[dict[str, Any]] = []
        page = 1
        while True:
            batch = self._call("GET", f"/issues?state=open&labels={label}&per_page=100&page={page}")
            out += [i for i in batch if "pull_request" not in i]
            if len(batch) < 100:
                return out
            page += 1

    def comments(self, number: int) -> list[dict[str, Any]]:
        out: list[dict[str, Any]] = []
        page = 1
        while True:
            batch = self._call("GET", f"/issues/{number}/comments?per_page=100&page={page}")
            out += batch
            if len(batch) < 100:
                return out
            page += 1

    def ensure_label(self, label: str) -> None:
        try:
            self._call(
                "POST", "/labels", {"name": label, "color": "c5def5", "description": "Opened by the nightly job"}
            )
        except urllib.error.HTTPError as exc:
            if exc.code != 422:
                raise

    def create_issue(self, title: str, body: str, label: str) -> int:
        made = self._call("POST", "/issues", {"title": title, "body": body, "labels": [label]})
        return int(made["number"])

    def add_comment(self, number: int, body: str) -> None:
        self._call("POST", f"/issues/{number}/comments", {"body": body})
