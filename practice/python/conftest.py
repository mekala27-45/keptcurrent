"""Fixtures the Python drill checkers share: the solution module under test and the drill data folder."""

import importlib.util
import os
from pathlib import Path

import pytest


@pytest.fixture
def solution():
    path = Path(os.environ["KC_SOLUTION"])
    spec = importlib.util.spec_from_file_location("kc_solution", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def data(request):
    return Path(request.fspath).resolve().parents[1] / "data"
