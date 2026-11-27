import os
from pathlib import Path

import psycopg
import pytest
from psycopg.rows import namedtuple_row

SCHEMA = Path(__file__).with_name("schema.sql").read_text(encoding="utf-8")


# Exemple : la fixture db du projet, une base PostgreSQL vidée et recréée pour chaque test
@pytest.fixture
def db():
    with psycopg.connect(os.environ["DATABASE_URL"], autocommit=True, row_factory=namedtuple_row) as conn:
        conn.execute(SCHEMA)
        yield conn
