"""Tests for the ruff configuration that freezes legacy_config."""

import tomllib
from pathlib import Path


# Good : the ruff configuration does freeze new imports, with the migration message
def test_ruff_bans_legacy_config_with_a_migration_message():
    """TID251 is selected and legacy_config is a banned API with its message."""
    config = tomllib.loads(Path(__file__).with_name("pyproject.toml").read_text(encoding="utf-8"))
    lint = config["tool"]["ruff"]["lint"]

    assert "TID251" in lint["extend-select"]
    banned = lint["flake8-tidy-imports"]["banned-api"]
    assert "removed on April 30" in banned["legacy_config"]["msg"]
