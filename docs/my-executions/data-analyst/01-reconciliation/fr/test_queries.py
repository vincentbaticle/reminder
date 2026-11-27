"""The reconciliation finds every kind of break that the inner join misses."""

from pathlib import Path

import duckdb
import pytest

HERE = Path(__file__).parent

# À éviter : la requête de la page, jointure interne et comparaison stricte, rejouée pour montrer ce qu'elle perd
INNER_JOIN_QUERY = """
SELECT s.trade_id
FROM source_trades s
JOIN reported_trades r ON r.trade_id = s.trade_id
WHERE s.notional <> r.notional OR s.counterparty_lei <> r.counterparty_lei
"""


# Exemple : une base en mémoire chargée avec le schéma et les données de l'exercice
@pytest.fixture
def db() -> duckdb.DuckDBPyConnection:
    connection = duckdb.connect()
    for name in ("schema.sql", "data.sql"):
        connection.execute((HERE / name).read_text(encoding="utf-8"))
    return connection


# Exemple : exécute un fichier de requête de l'exercice
def run(db: duckdb.DuckDBPyConnection, name: str) -> list[tuple]:
    return db.execute((HERE / name).read_text(encoding="utf-8")).fetchall()


# Bien : la transaction rejetée puis renvoyée apparaît deux fois, la clé n'est pas unique
def test_key_check_finds_the_resent_report(db: duckdb.DuckDBPyConnection) -> None:
    assert run(db, "check_key.sql") == [("T-2003", 2)]


# Bien : un statut par transaction, les manquantes, les en trop et le LEI NULL compris
def test_reconciliation_counts_each_status(db: duckdb.DuckDBPyConnection) -> None:
    assert dict(run(db, "reconciliation_2026_06_02.sql")) == {
        "ok": 3,
        "manquante": 2,
        "écart LEI": 2,
        "écart notionnel": 1,
        "en trop": 1,
    }


# Bien : la jointure interne voit deux écarts sur six, et signale à tort l'écart d'un centime
def test_inner_join_misses_breaks_and_ignores_tolerance(db: duckdb.DuckDBPyConnection) -> None:
    found = {row[0] for row in db.execute(INNER_JOIN_QUERY).fetchall()}
    assert found == {"T-2002", "T-2006", "T-2008"}
    assert not found & {"T-2004", "T-2005", "T-2007", "T-2010"}
