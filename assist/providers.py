"""Where a patch comes from. CI replays cassettes; a live model call is not built yet (see docs/not-built.md)."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from assist.flow import Patch


class Cassette:
    """Replays a recorded answer. The cassette is chosen by name; the context hash is recorded next to it."""

    def __init__(self, path: Path) -> None:
        self.path = path
        self.name = f"cassette:{path.stem}"
        self.calls: list[str] = []

    def propose(self, context: str) -> Patch:
        self.calls.append(hashlib.sha256(context.encode()).hexdigest())
        data = json.loads(self.path.read_text(encoding="utf-8"))
        return Patch(diff=data["diff"], rationale=data["rationale"])


class Live:
    """A live model call. Not built: it needs an API key in a repository secret and a daily budget."""

    name = "live"

    def propose(self, context: str) -> Patch:
        raise NotImplementedError("Live calls are not built. CI replays cassettes. See docs/not-built.md.")
