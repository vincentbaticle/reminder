import json
import sqlite3

import pytest
from idempotency import fingerprint, handle_create_order

SCHEMA = """
CREATE TABLE idempotency_records (
    customer_id INTEGER NOT NULL,
    idempotency_key TEXT NOT NULL,
    fingerprint TEXT NOT NULL,
    status TEXT NOT NULL,
    response TEXT,
    expires_at TEXT NOT NULL,
    UNIQUE (customer_id, idempotency_key)
);
CREATE TABLE orders (id INTEGER PRIMARY KEY AUTOINCREMENT, customer_id INTEGER, body TEXT);
"""
CART = {"items": [{"sku": "book-42", "quantity": 2}], "customer_id": 7}


# Example: a file database, so that a second connection plays the role of a second request
@pytest.fixture
def db_path(tmp_path):
    path = tmp_path / "orders.db"
    with sqlite3.connect(path) as connection:
        connection.executescript(SCHEMA)
    return path


@pytest.fixture
def db(db_path):
    connection = sqlite3.connect(db_path)
    yield connection
    connection.close()


# Example: the business creation, which stores the order and returns its representation
def create_order(db: sqlite3.Connection, request: dict) -> dict:
    cursor = db.execute(
        "INSERT INTO orders (customer_id, body) VALUES (?, ?)", (request["customer_id"], json.dumps(request))
    )
    return {"order_id": cursor.lastrowid, "status": "created"}


def count_orders(db: sqlite3.Connection) -> int:
    return db.execute("SELECT COUNT(*) FROM orders").fetchone()[0]


# Good: two equivalent JSON bodies give the same fingerprint, a different content another one
def test_fingerprint_ignores_key_order():
    assert fingerprint({"a": 1, "b": 2}) == fingerprint({"b": 2, "a": 1})
    assert fingerprint({"a": 1, "b": 2})[:8] == "43258cff"
    assert fingerprint({"a": 1, "b": 3})[:8] == "f9c6777f"


# Good: a retry after a timeout replays the first response, without a second order
def test_same_key_twice_creates_one_order(db):
    first = handle_create_order(db, 7, "key-1", CART, create_order)
    retry = handle_create_order(db, 7, "key-1", dict(reversed(CART.items())), create_order)

    assert first == (201, {}, {"order_id": 1, "status": "created"})
    assert retry == first
    assert count_orders(db) == 1


# Good: the same key with another content is an explicit conflict
def test_same_key_other_payload_is_a_conflict(db):
    handle_create_order(db, 7, "key-1", CART, create_order)
    status, _, body = handle_create_order(db, 7, "key-1", {**CART, "items": []}, create_order)

    assert status == 409
    assert body == {"error": "Key reused with another payload."}
    assert count_orders(db) == 1


# Good: two customers with the same key each get their own order
def test_same_key_for_two_customers_gives_two_orders(db):
    ada = handle_create_order(db, 7, "key-1", CART, create_order)
    grace = handle_create_order(db, 8, "key-1", {**CART, "customer_id": 8}, create_order)

    assert ada[2]["order_id"] != grace[2]["order_id"]
    assert count_orders(db) == 2


# Good: a request arriving while the first one is processed gets 409 with Retry-After
def test_request_during_processing_gets_retry_after(db, db_path):
    seen = {}

    # Example: the second request arrives on another connection while the first one is being created
    def slow_create_order(db: sqlite3.Connection, request: dict) -> dict:
        with sqlite3.connect(db_path) as other:
            seen["second"] = handle_create_order(other, 7, "key-1", request, create_order)
        return create_order(db, request)

    first = handle_create_order(db, 7, "key-1", CART, slow_create_order)

    assert seen["second"] == (409, {"Retry-After": "2"}, {"error": "Request in progress."})
    assert first[0] == 201
    assert count_orders(db) == 1


# Good: a failure during creation releases the key, and the new attempt starts over without a duplicate
def test_failure_releases_the_key(db):
    # Example: the stock is unavailable on the first attempt
    def failing_create_order(db: sqlite3.Connection, request: dict) -> dict:
        create_order(db, request)
        raise RuntimeError("stock service unavailable")

    with pytest.raises(RuntimeError):
        handle_create_order(db, 7, "key-1", CART, failing_create_order)

    assert db.execute("SELECT COUNT(*) FROM idempotency_records").fetchone()[0] == 0
    assert count_orders(db) == 0

    status, _, _ = handle_create_order(db, 7, "key-1", CART, create_order)
    assert status == 201
    assert count_orders(db) == 1


# Good: the key is stored for 24 hours, the cleanup job knows what to delete
def test_key_expires_after_24_hours(db):
    handle_create_order(db, 7, "key-1", CART, create_order)

    hours = db.execute(
        "SELECT ROUND((julianday(expires_at) - julianday('now')) * 24) FROM idempotency_records"
    ).fetchone()[0]
    assert hours == 24
