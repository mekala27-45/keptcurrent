"""Which files the text gates read.

Authored files are everything git tracks or would track, minus build output, third
party code, generated data and the reference copy of the build prompt.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

TEXT_SUFFIXES = {
    ".md",
    ".py",
    ".ps1",
    ".psm1",
    ".psd1",
    ".java",
    ".kt",
    ".gradle",
    ".xml",
    ".ts",
    ".tsx",
    ".js",
    ".mjs",
    ".cjs",
    ".css",
    ".json",
    ".yaml",
    ".yml",
    ".toml",
    ".sql",
    ".html",
    ".txt",
    ".j2",
    ".cfg",
    ".ini",
    ".sh",
    ".cs",
    ".csproj",
    ".properties",
    ".service",
    ".timer",
    ".example",
    ".sarif",
}
TEXT_NAMES = {"Makefile", "Dockerfile", ".gitignore", "NOTICE", "Jenkinsfile"}
SKIP_PARTS = {
    "node_modules",
    ".next",
    "out",
    ".git",
    ".venv",
    "__pycache__",
    "target",
    "build",
    "bin",
    "obj",
    ".gradle",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    "dist",
}
DATA_ROOTS = {"results", "evidence"}


def repo_files(root: Path) -> list[Path]:
    try:
        listed = subprocess.run(
            ["git", "ls-files", "--cached", "--others", "--exclude-standard"],
            cwd=root,
            check=True,
            capture_output=True,
            text=True,
        ).stdout.splitlines()
        candidates = [root / line for line in listed]
    except (OSError, subprocess.CalledProcessError):
        candidates = [p for p in root.rglob("*") if p.is_file()]
    return sorted(p for p in candidates if p.is_file())


def is_text(path: Path) -> bool:
    return path.suffix in TEXT_SUFFIXES or path.name in TEXT_NAMES


def authored_files(root: Path, *, include_data: bool = False) -> list[Path]:
    out: list[Path] = []
    for path in repo_files(root):
        rel = path.relative_to(root)
        if any(part in SKIP_PARTS for part in rel.parts):
            continue
        if not include_data and rel.parts[0] in DATA_ROOTS:
            continue
        if path.name in {"uv.lock", "package-lock.json", "go.sum", "LICENSE"}:
            continue
        if is_text(path):
            out.append(path)
    return out
