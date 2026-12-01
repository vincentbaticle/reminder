"""Shared setup: the tools folder is importable and the repository paths are fixtures."""

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))


@pytest.fixture(scope="session")
def root() -> Path:
    """The repository root."""
    return ROOT


@pytest.fixture(scope="session")
def docs(root: Path) -> Path:
    """The MkDocs docs folder."""
    return root / "docs"
