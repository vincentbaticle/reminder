import os
from pathlib import Path

import psycopg
import pytest
from psycopg.rows import namedtuple_row

SCHEMA = Path(__file__).with_name("schema.sql").read_text(encoding="utf-8")


# Exemple : la fabrique de connexions du projet, chaque appel ouvre une nouvelle connexion à la base jetable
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


# Exemple : une commande en attente de paiement, dans une table recréée pour chaque test
@pytest.fixture
def pending_order_id(db_factory):
    conn = db_factory()
    conn.execute(SCHEMA)
    conn.execute("INSERT INTO orders VALUES (42, 'pending', 4990, 'tok_card_ada')")
    return 42
