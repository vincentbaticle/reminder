"""The list-to-cook rate counts people who cooked the recipe of their list, the volume of lists does not."""

from pathlib import Path

import duckdb
import pytest

HERE = Path(__file__).parent

# Avoid: the query of the page, a volume of lists, replayed to show what it counts
LISTS_CREATED_QUERY = "SELECT COUNT(*) AS lists_created FROM shopping_lists WHERE created_at >= DATE '2026-11-02'"


# Example: an in-memory database loaded with the schema and the data of the exercise
@pytest.fixture
def db() -> duckdb.DuckDBPyConnection:
    connection = duckdb.connect()
    for name in ("schema.sql", "data.sql"):
        connection.execute((HERE / name).read_text(encoding="utf-8"))
    return connection


# Good: six users with a list in November, three cooked the recipe within 7 days
def test_list_to_cook_rate(db: duckdb.DuckDBPyConnection) -> None:
    sql = (HERE / "list_to_cook_rate.sql").read_text(encoding="utf-8")
    assert db.execute(sql).fetchone() == (6, 3, 50.0)


# Good: the volume counts eleven lists, duplicates and the December list included, and says nothing about cooking
def test_lists_created_counts_duplicates(db: duckdb.DuckDBPyConnection) -> None:
    assert db.execute(LISTS_CREATED_QUERY).fetchone() == (11,)
