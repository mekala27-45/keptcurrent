"""Download the artifacts of one GitHub Actions run into evidence/ci/<workflow>-<run id>/.

Usage: python scripts/fetch_ci_evidence.py <run_id> [<run_id> ...]

The run's name, commit, conclusion and URL are written beside the artifacts in run.json,
so a ledger entry can name the workflow run and the file that holds what it produced.
Only finished runs are fetched.
"""

from __future__ import annotations

import io
import json
import sys
import urllib.request
import zipfile
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
API = "https://api.github.com/repos/mekala27-45/keptcurrent"


def get(url: str, raw: bool = False) -> Any:
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        body = r.read()
    return body if raw else json.loads(body)


def fetch(run_id: str) -> Path:
    run = get(f"{API}/actions/runs/{run_id}")
    if run["status"] != "completed":
        raise SystemExit(f"run {run_id} is {run['status']}, not finished")
    folder = ROOT / "evidence" / "ci" / f"{run['name']}-{run_id}"
    folder.mkdir(parents=True, exist_ok=True)
    jobs = get(f"{API}/actions/runs/{run_id}/jobs?per_page=100")["jobs"]
    meta = {
        "run_id": run["id"],
        "workflow": run["name"],
        "event": run["event"],
        "head_sha": run["head_sha"],
        "conclusion": run["conclusion"],
        "created_at": run["created_at"],
        "updated_at": run["updated_at"],
        "html_url": run["html_url"],
        "jobs": [{"name": j["name"], "conclusion": j["conclusion"], "runner": j.get("runner_name")} for j in jobs],
    }
    (folder / "run.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    for art in get(f"{API}/actions/runs/{run_id}/artifacts?per_page=100")["artifacts"]:
        blob = get(f"{API}/actions/artifacts/{art['id']}/zip", raw=True)
        target = folder / art["name"]
        target.mkdir(exist_ok=True)
        with zipfile.ZipFile(io.BytesIO(blob)) as z:
            z.extractall(target)
    print(f"{meta['workflow']} {run_id} {meta['conclusion']}: {folder.relative_to(ROOT)}")
    return folder


if __name__ == "__main__":
    for rid in sys.argv[1:]:
        fetch(rid)
