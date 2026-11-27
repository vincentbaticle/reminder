"""The reconciliation finds every kind of break that the inner join misses."""

from pathlib import Path

import duckdb
import pytest

HERE = Path(__file__).parent

# Avoid: the query of the page, inner join and strict comparison, replayed to show what it loses
INNER_JOIN_QUERY = """
SELECT s.trade_id
FROM source_trades s
JOIN reported_trades r ON r.trade_id = s.trade_id
WHERE s.notional <> r.notional OR s.counterparty_lei <> r.counterparty_lei
"""


# Example: an in-memory database loaded with the schema and the data of the exercise
@pytest.fixture
def db() -> duckdb.DuckDBPyConnection:
    connection = duckdb.connect()
    for name in ("schema.sql", "data.sql"):
        connection.execute((HERE / name).read_text(encoding="utf-8"))
    return connection


# Example: runs one query file of the exercise
def run(db: duckdb.DuckDBPyConnection, name: str) -> list[tuple]:
    return db.execute((HERE / name).read_text(encoding="utf-8")).fetchall()


# Good: the trade rejected then sent again appears twice, the key is not unique
def test_key_check_finds_the_resent_report(db: duckdb.DuckDBPyConnection) -> None:
    assert run(db, "check_key.sql") == [("T-2003", 2)]


# Good: one status per trade, missing ones, extra ones and the NULL LEI included
def test_reconciliation_counts_each_status(db: duckdb.DuckDBPyConnection) -> None:
    assert dict(run(db, "reconciliation_2026_06_02.sql")) == {
        "ok": 3,
        "missing": 2,
        "LEI break": 2,
        "notional break": 1,
        "extra": 1,
    }


# Good: the inner join sees two breaks out of six, and wrongly flags the one-cent difference
def test_inner_join_misses_breaks_and_ignores_tolerance(db: duckdb.DuckDBPyConnection) -> None:
    found = {row[0] for row in db.execute(INNER_JOIN_QUERY).fetchall()}
    assert found == {"T-2002", "T-2006", "T-2008"}
    assert not found & {"T-2004", "T-2005", "T-2007", "T-2010"}
