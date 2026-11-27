import os
from pathlib import Path

import psycopg
import pytest
from psycopg.rows import namedtuple_row

SCHEMA = Path(__file__).with_name("schema.sql").read_text(encoding="utf-8")


# Example: the project's db fixture, a PostgreSQL database emptied and recreated for each test
@pytest.fixture
def db():
    with psycopg.connect(os.environ["DATABASE_URL"], autocommit=True, row_factory=namedtuple_row) as conn:
        conn.execute(SCHEMA)
        yield conn
