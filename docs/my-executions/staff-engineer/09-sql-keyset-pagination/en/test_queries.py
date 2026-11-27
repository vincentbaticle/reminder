import os
from datetime import datetime
from pathlib import Path

import pymysql
import pytest

HERE = Path(__file__).parent


# Example: read a SQL file and run it statement by statement
def run_file(cursor, name: str) -> list[tuple]:
    rows: list[tuple] = []
    for statement in (HERE / name).read_text(encoding="utf-8").split(";"):
        if statement.strip() and not all(line.startswith("--") for line in statement.strip().splitlines()):
            cursor.execute(statement)
            rows = list(cursor.fetchall())
    return rows


# Example: a database filled once for the whole test file
@pytest.fixture(scope="module")
def cursor():
    connection = pymysql.connect(
        host=os.environ.get("DB_HOST", "127.0.0.1"),
        user="root",
        password=os.environ["DB_PASSWORD"],
        database="shop",
        autocommit=True,
    )
    with connection.cursor() as cur:
        cur.execute("DROP TABLE IF EXISTS orders")
        cur.execute("SET SESSION cte_max_recursion_depth = 200000")
        run_file(cur, "schema.sql")
        run_file(cur, "data.sql")
        cur.execute("ANALYZE TABLE orders")
        cur.fetchall()
        yield cur
    connection.close()


# Example: the Extra column of the MySQL plan for a query
def explain_extra(cursor, name: str) -> str:
    query = (HERE / name).read_text(encoding="utf-8")
    cursor.execute("EXPLAIN " + query.strip().rstrip(";"))
    columns = [column[0] for column in cursor.description]
    return str(dict(zip(columns, cursor.fetchone(), strict=True))["Extra"])


# Example: the number of entries read by the engine for a query
def rows_read(cursor, name: str) -> int:
    cursor.execute("FLUSH STATUS")
    run_file(cursor, name)
    cursor.execute("SHOW SESSION STATUS LIKE 'Handler_read%'")
    return sum(int(value) for _, value in cursor.fetchall())


# Good: the query of the slow page returns the customer's last 50 orders, newest first
def test_slow_query_returns_the_last_50_orders(cursor):
    rows = run_file(cursor, "slow_query.sql")

    assert len(rows) == 50
    assert {row[1] for row in rows} == {123}
    assert [row[2] for row in rows] == sorted((row[2] for row in rows), reverse=True)


# Good: with the composite index, MySQL no longer sorts by itself (Using filesort disappears)
def test_composite_index_removes_the_filesort(cursor):
    assert "Using filesort" in explain_extra(cursor, "slow_query.sql")

    run_file(cursor, "composite_index.sql")
    try:
        assert "Using filesort" not in explain_extra(cursor, "slow_query.sql")
    finally:
        cursor.execute("DROP INDEX idx_orders_customer_created ON orders")


# Good: keyset pagination returns exactly the same page as the OFFSET
def test_keyset_page_equals_offset_page(cursor):
    offset_rows = run_file(cursor, "offset_page.sql")
    keyset_rows = run_file(cursor, "keyset_page.sql")

    assert len(offset_rows) == 50
    assert keyset_rows == offset_rows
    assert offset_rows[0][:3] == (98430, 123, datetime(2026, 3, 14, 10, 22, 5))


# Avoid: a cursor on the date alone loses order 98430, created in the same second as 98431
def test_date_only_cursor_loses_an_order(cursor):
    cursor.execute(
        "SELECT id FROM orders WHERE customer_id = 123 AND created_at < '2026-03-14 10:22:05'"
        " ORDER BY created_at DESC, id DESC LIMIT 50"
    )
    ids = [row[0] for row in cursor.fetchall()]

    assert 98430 not in ids


TUPLE_KEYSET = (
    "SELECT id, customer_id, created_at, status FROM orders WHERE customer_id = 123"
    " AND (created_at, id) < ('2026-03-14 10:22:05', 98431)"
    " ORDER BY created_at DESC, id DESC LIMIT 50"
)


# Good: with the index, the OFFSET reads more than 100,000 entries and keyset pagination about fifty
def test_keyset_reads_far_fewer_entries_than_offset(cursor):
    run_file(cursor, "composite_index.sql")
    try:
        offset_reads = rows_read(cursor, "offset_page.sql")
        keyset_reads = rows_read(cursor, "keyset_page.sql")
    finally:
        cursor.execute("DROP INDEX idx_orders_customer_created ON orders")

    assert offset_reads > 100_000
    assert keyset_reads < 100


# Avoid: in MySQL 8.4, the tuple comparison gives the right page but rereads the customer's whole history
def test_tuple_comparison_does_not_narrow_the_range(cursor):
    run_file(cursor, "composite_index.sql")
    try:
        cursor.execute("FLUSH STATUS")
        cursor.execute(TUPLE_KEYSET)
        rows = list(cursor.fetchall())
        cursor.execute("SHOW SESSION STATUS LIKE 'Handler_read%'")
        reads = sum(int(value) for _, value in cursor.fetchall())
    finally:
        cursor.execute("DROP INDEX idx_orders_customer_created ON orders")

    assert rows == run_file(cursor, "keyset_page.sql")
    assert reads > 100_000
