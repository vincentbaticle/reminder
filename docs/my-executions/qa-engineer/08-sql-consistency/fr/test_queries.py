from datetime import datetime
from pathlib import Path

import duckdb
import pytest

HERE = Path(__file__).parent


# Exemple : une base DuckDB en mémoire, chargée avec le schéma et les données de l'exercice
@pytest.fixture
def db():
    connection = duckdb.connect()
    connection.execute((HERE / "schema.sql").read_text(encoding="utf-8"))
    connection.execute((HERE / "data.sql").read_text(encoding="utf-8"))
    yield connection
    connection.close()


# Exemple : lance une requête de l'exercice et renvoie ses lignes
def run(db, name: str) -> list[tuple]:
    return db.execute((HERE / name).read_text(encoding="utf-8")).fetchall()


# Bien : seule la commande 102, payée deux fois, ressort
def test_double_payments_finds_order_paid_twice(db):
    assert run(db, "double_payments.sql") == [(102, 2, 8000)]


# Bien : la requête recommandée garde la commande 103, payée sans aucun paiement réussi
def test_amount_mismatch_keeps_paid_order_without_payment(db):
    rows = set(run(db, "amount_mismatch.sql"))

    assert rows == {(102, 4000, 8000), (103, 3000, 0), (107, 5000, 4500)}


# Bien : la requête à éviter perd la commande 103, la plus grave
def test_amount_mismatch_avoid_loses_order_without_payment(db):
    rows = set(run(db, "amount_mismatch_avoid.sql"))

    assert rows == {(102, 4000, 8000), (107, 5000, 4500)}
    assert not any(order_id == 103 for order_id, _, _ in rows)


# Bien : le remboursement de la commande 104 ne la fait pas passer pour incohérente
def test_amount_mismatch_ignores_refunded_payments(db):
    assert all(order_id != 104 for order_id, _, _ in run(db, "amount_mismatch.sql"))


# Bien : le paiement 9 pointe vers une commande qui n'existe pas
def test_orphan_payments_finds_payment_without_order(db):
    assert run(db, "orphan_payments.sql") == [(9, 999, 1800, datetime(2026, 11, 27, 9, 45))]
