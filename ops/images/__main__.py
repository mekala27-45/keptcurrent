"""Scan the before and after images of a base image move with grype and compare the ids.

    python -m ops.images --plan ops/images/audit-export.yaml --out work/images \
        [--built-before docker:keptcurrent/audit-export:before --built-after docker:keptcurrent/audit-export:after]

The base images are scanned by their pinned digests. The built images, when
given, are scanned too, so the effect of the base move can be told apart from
the packages the unit installs on top.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import yaml

from ops.images.diff import compare, load, summary_lines
from scan.runner import call, go_version, grype_db, tool


def scan(exe: str, ref: str, out: Path) -> Path:
    target = ref if ref.startswith(("docker:", "registry:", "oci-")) else f"registry:{ref}"
    call([exe, target, "-o", f"json={out}", "-q"], ok={0})
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="ops.images")
    ap.add_argument("--plan", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--built-before")
    ap.add_argument("--built-after")
    args = ap.parse_args(argv)
    plan = yaml.safe_load(args.plan.read_text(encoding="utf-8"))
    args.out.mkdir(parents=True, exist_ok=True)
    exe = tool("grype")
    version = go_version(exe, "github.com/anchore/grype")
    built = grype_db(exe)
    pairs = [("base", plan["before"]["image"], plan["after"]["image"])]
    if args.built_before and args.built_after:
        pairs.append(("built", args.built_before, args.built_after))
    result: dict[str, object] = {"unit": plan["unit"], "grype": version, "database_built": built}
    lines = [f"grype {version}, database built {built}"]
    for label, before_ref, after_ref in pairs:
        b = scan(exe, before_ref, args.out / f"{label}-before.json")
        a = scan(exe, after_ref, args.out / f"{label}-after.json")
        diff = compare(load(b, before_ref), load(a, after_ref))
        result[label] = diff
        lines += summary_lines(diff, label)
    (args.out / "diff.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    (args.out / "lines.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
