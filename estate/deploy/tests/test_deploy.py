"""The deploy unit: every third party base image is pinned by digest, every manifest parses."""

from __future__ import annotations

import re
from pathlib import Path

import yaml

DEPLOY = Path(__file__).resolve().parents[1]
ROOT = DEPLOY.parents[1]
DIGEST = re.compile(r"@sha256:[0-9a-f]{64}$")


def test_every_base_image_is_pinned_by_digest_and_listed() -> None:
    pins = (ROOT / "docs" / "pins.md").read_text(encoding="utf-8")
    dockerfiles = sorted(DEPLOY.glob("images/*/Dockerfile"))
    assert len(dockerfiles) == 5
    for dockerfile in dockerfiles:
        base = re.search(r"^FROM\s+(\S+)", dockerfile.read_text(encoding="utf-8"), re.M)
        assert base, dockerfile
        assert DIGEST.search(base.group(1)), base.group(1)
        assert base.group(1).split("@")[1] in pins


def test_every_manifest_parses_and_names_a_workload() -> None:
    manifests = sorted(DEPLOY.glob("k8s/*.yaml"))
    assert manifests
    for path in manifests:
        doc = yaml.safe_load(path.read_text(encoding="utf-8"))
        assert doc["kind"] in {"Deployment", "StatefulSet"}
        assert doc["spec"]["template"]["spec"]["containers"]


def test_third_party_images_in_manifests_are_pinned() -> None:
    for path in sorted(DEPLOY.glob("k8s/*.yaml")):
        for c in yaml.safe_load(path.read_text(encoding="utf-8"))["spec"]["template"]["spec"]["containers"]:
            if not c["image"].startswith("keptcurrent/"):
                assert DIGEST.search(c["image"]), c["image"]
