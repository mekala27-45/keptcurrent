#!/usr/bin/env bash
# Clean checkout demo. Clones the repository into an empty folder, installs from the lock file, then runs
# the gates, the slice narrated, and the full test suite. Lab only: generated data, local accounts on a
# throwaway machine (the transfers lab needs root or passwordless sudo, sshd and PowerShell 7).
#   scripts/demo.sh [source] [ref]     source defaults to this checkout, ref to HEAD
set -euo pipefail
src="${1:-$(git rev-parse --show-toplevel)}"
ref="${2:-$(git -C "$src" rev-parse HEAD)}"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
echo "== Clean clone of $ref into $work"
git clone -q --no-local "$src" "$work/keptcurrent"
cd "$work/keptcurrent"
git -c advice.detachedHead=false checkout -q "$ref"
echo "commit $(git rev-parse HEAD)  status: $(git status --porcelain | wc -l) changed files"
echo "== Install from uv.lock"
uv sync --frozen -q
echo "== Gates"
uv run ruff check .
uv run mypy
uv run python scripts/gates.py
uv run python scripts/demo.py
echo "== Full test suite"
uv run pytest -q
