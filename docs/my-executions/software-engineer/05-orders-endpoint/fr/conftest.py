import os
from pathlib import Path

import psycopg
import pytest
from app import app
from fastapi.testclient import TestClient

SCHEMA = Path(__file__).with_name("schema.sql").read_text(encoding="utf-8")
ADA, GRACE = 42, 7
ADA_HEADERS = {"Authorization": "Bearer token-ada"}

# Exemple : sept commandes d'ada, dont deux créées à la même seconde, et deux commandes de grace
ORDERS = [
    (1, ADA, "paid", 1200, "2026-03-01T09:00:00+00:00"),
    (2, ADA, "shipped", 4500, "2026-03-02T09:00:00+00:00"),
    (3, ADA, "shipped", 990, "2026-03-03T09:00:00+00:00"),
    (4, ADA, "cancelled", 2000, "2026-03-03T09:00:00+00:00"),
    (5, ADA, "pending", 3100, "2026-03-04T09:00:00+00:00"),
    (6, ADA, "shipped", 760, "2026-03-05T09:00:00+00:00"),
    (7, ADA, "paid", 1500, "2026-03-06T09:00:00+00:00"),
    (8, GRACE, "shipped", 8800, "2026-03-02T10:00:00+00:00"),
    (9, GRACE, "paid", 1300, "2026-03-07T10:00:00+00:00"),
]


# Exemple : une base PostgreSQL recréée et remplie pour chaque test
@pytest.fixture
def db():
    with psycopg.connect(os.environ["DATABASE_URL"], autocommit=True) as conn:
        conn.execute(SCHEMA)
        for order in ORDERS:
            conn.execute(
                "INSERT INTO orders (id, customer_id, status, total_cents, created_at) VALUES (%s, %s, %s, %s, %s)",
                order,
            )
        yield conn


# Exemple : le client HTTP de test de FastAPI, branché sur la base du test
@pytest.fixture
def client(db):
    return TestClient(app)
