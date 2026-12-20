"""Shared fixtures: a built copy of the test catalog (tests/fixtures/catalog) and, when present, the real catalog."""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "tools"))

import build_all  # noqa: E402

FIXTURE = REPO / "tests" / "fixtures" / "catalog"
INPUTS = ("metadata.yaml", "data", "knowledge")


@pytest.fixture(scope="session")
def fixture_root(tmp_path_factory) -> Path:
    """A fresh copy of the fixture's inputs, built once with tools/build_all.py."""
    root = tmp_path_factory.mktemp("catalog")
    for name in INPUTS:
        src = FIXTURE / name
        if src.is_dir():
            shutil.copytree(src, root / name)
        elif src.is_file():
            shutil.copy2(src, root / name)
    assert build_all.main(["--root", str(root)]) == 0
    return root


def real_built() -> bool:
    return any((REPO / "data" / "courses").glob("*.yaml")) and (REPO / "docs" / "courses").is_dir()


def roots(fixture_root) -> list[Path]:
    return [fixture_root] + ([REPO] if real_built() else [])


@pytest.fixture(scope="session", params=["fixture", "repo"])
def built_root(request, fixture_root) -> Path:
    """Each content test runs on the built fixture and, when the real data is built, on this repository."""
    if request.param == "repo":
        if not real_built():
            pytest.skip("real catalog not built yet (no data/courses/*.yaml or docs/courses/)")
        return REPO
    return fixture_root
