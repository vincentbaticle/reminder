"""The window function keeps one current row per trade, the UTI check counts trades, not rows."""

from decimal import Decimal
from pathlib import Path

import duckdb
import pytest

HERE = Path(__file__).parent

# Avoid: the query of the page, join on the version alone, replayed to show what it mixes up
MAX_VERSION_QUERY = """
SELECT e.*
FROM trade_events e
JOIN (SELECT MAX(version) AS v FROM trade_events GROUP BY trade_id) last
  ON e.version = last.v
"""

# Avoid: counting rows instead of distinct trades
COUNT_ROWS_QUERY = "SELECT uti FROM trade_events GROUP BY uti HAVING COUNT(*) > 1 ORDER BY uti"


# Example: an in-memory database loaded with the schema and the extract of the statement
@pytest.fixture
def db() -> duckdb.DuckDBPyConnection:
    connection = duckdb.connect()
    for name in ("schema.sql", "data.sql"):
        connection.execute((HERE / name).read_text(encoding="utf-8"))
    return connection


# Example: runs one query file of the exercise
def run(db: duckdb.DuckDBPyConnection, name: str) -> list[tuple]:
    return db.execute((HERE / name).read_text(encoding="utf-8")).fetchall()


# Good: three trades in, two rows out, announced before running
def test_latest_version_keeps_one_live_row_per_trade(db: duckdb.DuckDBPyConnection) -> None:
    assert sorted(run(db, "latest_version.sql")) == [
        ("T-1001", 2, "MODI", Decimal("12000000.00"), "UTI-AAA-1001"),
        ("T-1003", 1, "NEWT", Decimal("7500000.00"), "UTI-AAA-1002"),
    ]


# Good: the join on the version alone returns seven rows, with duplicates and old versions
def test_max_version_join_mixes_trades(db: duckdb.DuckDBPyConnection) -> None:
    rows = db.execute(MAX_VERSION_QUERY).fetchall()
    assert len(rows) == 7
    assert ("T-1001", 1) in {(row[0], row[1]) for row in rows}


# Good: a single UTI points to two trades
def test_shared_uti_counts_distinct_trades(db: duckdb.DuckDBPyConnection) -> None:
    assert run(db, "shared_uti.sql") == [("UTI-AAA-1002", 2, "T-1002, T-1003")]


# Good: COUNT(*) takes the two versions of T-1001 for a duplicate
def test_counting_rows_flags_versions_as_duplicates(db: duckdb.DuckDBPyConnection) -> None:
    assert db.execute(COUNT_ROWS_QUERY).fetchall() == [("UTI-AAA-1001",), ("UTI-AAA-1002",)]
