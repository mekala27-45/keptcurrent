"""The path from a direct dependency to the vulnerable one, read from what the build resolved.

Maven units: the CycloneDX SBOM the build writes, which carries the dependency graph.
Gradle: the resolved runtime tree. npm and NuGet: their lockfiles. Python: the installed
environment's Requires data. Each returns a list of package names, direct first.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
from collections import deque
from pathlib import Path
from typing import Any


def _bfs(graph: dict[str, list[str]], roots: list[str], match: str) -> list[str]:
    seen: set[str] = set()
    queue: deque[list[str]] = deque([[r] for r in roots])
    while queue:
        path = queue.popleft()
        node = path[-1]
        if node in seen:
            continue
        seen.add(node)
        name = _name(node)
        if name == match or name.split(":")[-1] == match:
            return [_name(n) for n in path]
        for child in graph.get(node, []):
            queue.append([*path, child])
    return []


def _name(node: str) -> str:
    """pkg:maven/group/artifact@1.0?type=jar -> group:artifact; plain names pass through."""
    m = re.match(r"pkg:maven/([^/]+)/([^@?]+)", node)
    if m:
        return f"{m.group(1)}:{m.group(2)}"
    m = re.match(r"pkg:\w+/([^@?]+)", node)
    if m:
        return m.group(1)
    return node.split("@")[0] if node.count("@") == 1 and not node.startswith("@") else node


def from_cyclonedx(sbom: dict[str, Any], package: str) -> list[str]:
    root = sbom.get("metadata", {}).get("component", {}).get("bom-ref", "")
    graph = {d["ref"]: list(d.get("dependsOn", [])) for d in sbom.get("dependencies", [])}
    direct = graph.get(root, [])
    return _bfs(graph, direct, package)


def from_npm_lock(lock: dict[str, Any], package: str) -> list[str]:
    packages = lock.get("packages", {})
    root = packages.get("", {})
    direct = list(root.get("dependencies", {}))
    graph = {}
    for key, meta in packages.items():
        if key.startswith("node_modules/"):
            name = key.split("node_modules/")[-1]
            graph[name] = list(meta.get("dependencies", {}))
    return _bfs(graph, direct, package)


def from_nuget_lock(lock: dict[str, Any], package: str) -> list[str]:
    graph: dict[str, list[str]] = {}
    direct: list[str] = []
    for framework in lock.get("dependencies", {}).values():
        for name, meta in framework.items():
            graph[name] = list(meta.get("dependencies", {}))
            if meta.get("type") == "Direct":
                direct.append(name)
    return _bfs(graph, direct, package)


def from_gradle_tree(text: str, package: str) -> list[str]:
    stack: list[tuple[int, str]] = []
    for line in text.splitlines():
        m = re.match(r"^([| ]*)[+\\]--- ([^:\s]+):([^:\s]+):?(\S*)", line)
        if not m:
            continue
        depth = len(m.group(1)) // 5
        name = f"{m.group(2)}:{m.group(3)}"
        stack = stack[:depth]
        stack.append((depth, name))
        if name == package:
            return [n for _, n in stack]
    return []


def from_python(requirements: Path, python: Path | None, package: str) -> list[str]:
    declared = {
        re.split(r"[=<>\[ ]", line.strip(), maxsplit=1)[0].lower()
        for line in requirements.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.startswith("#")
    }
    target = package.lower()
    if python is None or not python.exists():
        return [target] if target in declared else []
    out = subprocess.run(
        ["uv", "pip", "show", "-p", str(python), target],
        capture_output=True,
        text=True,
        check=False,
        env={**os.environ},
    ).stdout
    m = re.search(r"^Required-by:\s*(.*)$", out, re.M)
    parents = [p.strip().lower() for p in (m.group(1).split(",") if m else []) if p.strip()]
    for parent in parents:
        if parent in declared:
            return [parent, target]
    return [target] if target in declared else []


def resolve(
    unit_dir: Path, package: str, ecosystem: str, sbom: Path | None = None, gradle_tree: Path | None = None
) -> list[str]:
    if ecosystem == "Maven" and gradle_tree is not None and gradle_tree.exists():
        return from_gradle_tree(gradle_tree.read_text(encoding="utf-8"), package)
    if ecosystem == "Maven" and sbom is not None and sbom.exists():
        return from_cyclonedx(json.loads(sbom.read_text(encoding="utf-8")), package)
    if ecosystem == "npm" and (unit_dir / "package-lock.json").exists():
        return from_npm_lock(json.loads((unit_dir / "package-lock.json").read_text(encoding="utf-8")), package)
    if ecosystem == "NuGet":
        for lock in unit_dir.rglob("packages.lock.json"):
            if "tests" not in lock.parts:
                return from_nuget_lock(json.loads(lock.read_text(encoding="utf-8")), package)
    if ecosystem == "PyPI" and (unit_dir / "requirements.txt").exists():
        py = unit_dir / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
        return from_python(unit_dir / "requirements.txt", py if py.exists() else None, package)
    return []
