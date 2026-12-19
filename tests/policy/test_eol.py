"""The end of life check on the deploy base images (policy/eol.py and policy/eol.yaml)."""

from __future__ import annotations

import re
from datetime import date
from pathlib import Path

import pytest

from policy import eol

TABLE = eol.load()


def test_every_image_in_the_table_names_known_components() -> None:
    for image, keys in TABLE["images"].items():
        assert keys, image
        for key in keys:
            assert key in TABLE["components"], (image, key)


def test_every_component_has_a_date_and_a_pinned_source() -> None:
    sources = TABLE["sources"]
    for key, part in TABLE["components"].items():
        date.fromisoformat(str(part["eol"]))
        assert part["source"] in sources, key
    for name, url in sources.items():
        assert re.search(r"/[0-9a-f]{40}/", url), name


@pytest.mark.parametrize(
    ("image", "on", "verdict"),
    [
        ("node:14-alpine", date(2023, 4, 30), "supported"),
        ("node:14-alpine", date(2023, 5, 1), "ended"),
        ("node:24-alpine", date(2026, 12, 12), "supported"),
        ("eclipse-temurin:17-jre-focal", date(2026, 12, 12), "ended"),
        ("eclipse-temurin:17-jre-noble", date(2026, 12, 12), "supported"),
        ("mcr.microsoft.com/dotnet/aspnet:6.0", date(2026, 12, 12), "ended"),
        ("mcr.microsoft.com/dotnet/aspnet:10.0", date(2026, 12, 12), "supported"),
        ("python:3.9-slim-buster", date(2026, 12, 12), "ended"),
        ("python:3.11-slim-bookworm", date(2026, 12, 12), "supported"),
        ("alpine:3.20", date(2026, 12, 12), "unknown"),
    ],
)
def test_check_image(image: str, on: date, verdict: str) -> None:
    assert eol.check_image(image, TABLE, on)[0] == verdict


def test_an_image_is_ended_when_any_part_has_ended() -> None:
    verdict, ended, parts = eol.check_image("python:3.9-slim-buster", TABLE, date(2025, 1, 1))
    assert verdict == "ended"
    assert len(parts) == 2
    assert ended == ["Debian 10 ended 2024-06-30"]


def test_base_image_strips_the_digest(tmp_path: Path) -> None:
    dockerfile = tmp_path / "Dockerfile"
    dockerfile.write_text("# a comment\nFROM node:24-alpine@sha256:" + "0" * 64 + "\nUSER node\n", encoding="utf-8")
    assert eol.base_image(dockerfile) == "node:24-alpine"


def test_a_dockerfile_without_from_is_an_error(tmp_path: Path) -> None:
    dockerfile = tmp_path / "Dockerfile"
    dockerfile.write_text("USER node\n", encoding="utf-8")
    with pytest.raises(ValueError):
        eol.base_image(dockerfile)


def test_the_practice_images_on_main_have_ended() -> None:
    checks = {c.file: c for c in eol.check_tree(eol.ROOT, date(2026, 12, 12))}
    for unit in ("eligibility-api", "member-portal", "rules-service"):
        assert checks[f"estate/deploy/images/{unit}/Dockerfile"].verdict == "ended", unit
