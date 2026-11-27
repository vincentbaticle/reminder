"""Distinct users against the same weekday show the Android drop, the funnel places it at login on 5.0."""

from pathlib import Path

import duckdb
import pytest

HERE = Path(__file__).parent
MONDAY = "DATE '2026-11-16'"

# Avoid: the query of the page, events compared with the day before, replayed to show what it hides
EVENTS_QUERY = """
SELECT CAST(event_time AS DATE) AS day, COUNT(*) AS events
FROM events
WHERE event_time >= CURRENT_DATE - INTERVAL '2 days'
GROUP BY 1
ORDER BY 1
"""


# Example: an in-memory database loaded with the schema and the data of the exercise
@pytest.fixture
def db() -> duckdb.DuckDBPyConnection:
    connection = duckdb.connect()
    for name in ("schema.sql", "data.sql"):
        connection.execute((HERE / name).read_text(encoding="utf-8"))
    return connection


# Example: the query reads CURRENT_DATE, the test pins it to Monday 16 November 2026, the day of the statement
def on_monday(sql: str) -> str:
    return sql.replace("CURRENT_DATE", MONDAY)


# Good: only Android drops, by about 25%, iOS and the web stay stable
def test_active_users_against_same_weekday(db: duckdb.DuckDBPyConnection) -> None:
    sql = on_monday((HERE / "active_users_by_platform.sql").read_text(encoding="utf-8"))
    assert db.execute(sql).fetchall() == [
        ("android", 330, 442.0, -25.3),
        ("ios", 301, 303.0, -0.7),
        ("web", 63, 63.0, 0.8),
    ]


# Good: login falls from 92% to 49% on 5.0 only
def test_login_funnel_by_version(db: duckdb.DuckDBPyConnection) -> None:
    sql = (HERE / "login_funnel_by_version.sql").read_text(encoding="utf-8")
    assert db.execute(sql).fetchall() == [("4.9", 290, 267, 92.1), ("5.0", 300, 146, 48.7)]


# Good: counting events against the day before shows a rise on the day of the drop
def test_counting_events_hides_the_drop(db: duckdb.DuckDBPyConnection) -> None:
    (_, saturday), (_, sunday) = db.execute(on_monday(EVENTS_QUERY)).fetchall()
    assert sunday > saturday
