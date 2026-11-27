"""Tests for the command usage query on the collected events."""

from pathlib import Path

import duckdb
import pytest

HERE = Path(__file__).parent


# Example: loads the schema, the data and the query into an in-memory DuckDB database
def run_query() -> list[tuple]:
    """Return the rows of command_usage.sql on the sample events."""
    con = duckdb.connect()
    for name in ("schema.sql", "data.sql"):
        con.execute((HERE / name).read_text(encoding="utf-8"))
    return con.execute((HERE / "command_usage.sql").read_text(encoding="utf-8")).fetchall()


# Good: the ranking shows env-create slow and fragile, and the failure outside the window does not count
def test_usage_ranks_commands_and_flags_env_create():
    """Runs, teams, p95 in seconds and failure rate per command, most used first."""
    rows = {command: rest for command, *rest in run_query()}

    assert list(rows) == ["test", "env-create", "dashboard"]
    runs, teams, p95_seconds, failure_pct = rows["test"]
    assert (runs, teams, float(failure_pct)) == (20, 4, 5.0)
    assert p95_seconds == pytest.approx(39.525)
    runs, teams, p95_seconds, failure_pct = rows["env-create"]
    assert (runs, teams, float(failure_pct)) == (10, 2, 20.0)
    assert p95_seconds > 300
    assert rows["dashboard"][0] == 2
    assert float(rows["dashboard"][3]) == 0.0
