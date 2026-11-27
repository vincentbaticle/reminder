import os
from pathlib import Path

import psycopg
import pytest
from psycopg.rows import namedtuple_row

SCHEMA = Path(__file__).with_name("schema.sql").read_text(encoding="utf-8")


# Example: the project's connection factory, each call opens a new connection to the throwaway database
@pytest.fixture
def db_factory():
    connections = []

    def connect():
        conn = psycopg.connect(os.environ["DATABASE_URL"], autocommit=True, row_factory=namedtuple_row)
        connections.append(conn)
        return conn

    yield connect
    for conn in connections:
        conn.close()


# Example: an order waiting for payment, in a table recreated for each test
@pytest.fixture
def pending_order_id(db_factory):
    conn = db_factory()
    conn.execute(SCHEMA)
    conn.execute("INSERT INTO orders VALUES (42, 'pending', 4990, 'tok_card_ada')")
    return 42
