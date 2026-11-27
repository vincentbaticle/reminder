"""The list-to-cook rate counts people who cooked the recipe of their list, the volume of lists does not."""

from pathlib import Path

import duckdb
import pytest

HERE = Path(__file__).parent

# À éviter : la requête de la page, un volume de listes, rejouée pour montrer ce qu'elle compte
LISTS_CREATED_QUERY = "SELECT COUNT(*) AS lists_created FROM shopping_lists WHERE created_at >= DATE '2026-11-02'"


# Exemple : une base en mémoire chargée avec le schéma et les données de l'exercice
@pytest.fixture
def db() -> duckdb.DuckDBPyConnection:
    connection = duckdb.connect()
    for name in ("schema.sql", "data.sql"):
        connection.execute((HERE / name).read_text(encoding="utf-8"))
    return connection


# Bien : six utilisateurs avec une liste en novembre, trois ont cuisiné la recette dans les 7 jours
def test_list_to_cook_rate(db: duckdb.DuckDBPyConnection) -> None:
    sql = (HERE / "list_to_cook_rate.sql").read_text(encoding="utf-8")
    assert db.execute(sql).fetchone() == (6, 3, 50.0)


# Bien : le volume compte onze listes, doublons et liste de décembre compris, sans rien dire de la cuisine
def test_lists_created_counts_duplicates(db: duckdb.DuckDBPyConnection) -> None:
    assert db.execute(LISTS_CREATED_QUERY).fetchone() == (11,)
