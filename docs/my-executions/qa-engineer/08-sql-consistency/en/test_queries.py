from datetime import datetime
from pathlib import Path

import duckdb
import pytest

HERE = Path(__file__).parent


# Example: an in-memory DuckDB database, loaded with the schema and data of the exercise
@pytest.fixture
def db():
    connection = duckdb.connect()
    connection.execute((HERE / "schema.sql").read_text(encoding="utf-8"))
    connection.execute((HERE / "data.sql").read_text(encoding="utf-8"))
    yield connection
    connection.close()


# Example: runs one query of the exercise and returns its rows
def run(db, name: str) -> list[tuple]:
    return db.execute((HERE / name).read_text(encoding="utf-8")).fetchall()


# Good: only order 102, paid twice, comes out
def test_double_payments_finds_order_paid_twice(db):
    assert run(db, "double_payments.sql") == [(102, 2, 8000)]


# Good: the recommended query keeps order 103, paid without any successful payment
def test_amount_mismatch_keeps_paid_order_without_payment(db):
    rows = set(run(db, "amount_mismatch.sql"))

    assert rows == {(102, 4000, 8000), (103, 3000, 0), (107, 5000, 4500)}


# Good: the query to avoid loses order 103, the most serious one
def test_amount_mismatch_avoid_loses_order_without_payment(db):
    rows = set(run(db, "amount_mismatch_avoid.sql"))

    assert rows == {(102, 4000, 8000), (107, 5000, 4500)}
    assert not any(order_id == 103 for order_id, _, _ in rows)


# Good: the refund of order 104 does not make it look inconsistent
def test_amount_mismatch_ignores_refunded_payments(db):
    assert all(order_id != 104 for order_id, _, _ in run(db, "amount_mismatch.sql"))


# Good: payment 9 points to an order that does not exist
def test_orphan_payments_finds_payment_without_order(db):
    assert run(db, "orphan_payments.sql") == [(9, 999, 1800, datetime(2026, 11, 27, 9, 45))]
