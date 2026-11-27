"""The window function keeps one current row per trade, the UTI check counts trades, not rows."""

from decimal import Decimal
from pathlib import Path

import duckdb
import pytest

HERE = Path(__file__).parent

# À éviter : la requête de la page, jointure sur la seule version, rejouée pour montrer ce qu'elle mélange
MAX_VERSION_QUERY = """
SELECT e.*
FROM trade_events e
JOIN (SELECT MAX(version) AS v FROM trade_events GROUP BY trade_id) last
  ON e.version = last.v
"""

# À éviter : compter les lignes au lieu des transactions distinctes
COUNT_ROWS_QUERY = "SELECT uti FROM trade_events GROUP BY uti HAVING COUNT(*) > 1 ORDER BY uti"


# Exemple : une base en mémoire chargée avec le schéma et l'extrait de l'énoncé
@pytest.fixture
def db() -> duckdb.DuckDBPyConnection:
    connection = duckdb.connect()
    for name in ("schema.sql", "data.sql"):
        connection.execute((HERE / name).read_text(encoding="utf-8"))
    return connection


# Exemple : exécute un fichier de requête de l'exercice
def run(db: duckdb.DuckDBPyConnection, name: str) -> list[tuple]:
    return db.execute((HERE / name).read_text(encoding="utf-8")).fetchall()


# Bien : trois transactions en entrée, deux lignes en sortie, annoncées avant d'exécuter
def test_latest_version_keeps_one_live_row_per_trade(db: duckdb.DuckDBPyConnection) -> None:
    assert sorted(run(db, "latest_version.sql")) == [
        ("T-1001", 2, "MODI", Decimal("12000000.00"), "UTI-AAA-1001"),
        ("T-1003", 1, "NEWT", Decimal("7500000.00"), "UTI-AAA-1002"),
    ]


# Bien : la jointure sur la seule version renvoie sept lignes, avec des doublons et d'anciennes versions
def test_max_version_join_mixes_trades(db: duckdb.DuckDBPyConnection) -> None:
    rows = db.execute(MAX_VERSION_QUERY).fetchall()
    assert len(rows) == 7
    assert ("T-1001", 1) in {(row[0], row[1]) for row in rows}


# Bien : un seul UTI désigne deux transactions
def test_shared_uti_counts_distinct_trades(db: duckdb.DuckDBPyConnection) -> None:
    assert run(db, "shared_uti.sql") == [("UTI-AAA-1002", 2, "T-1002, T-1003")]


# Bien : COUNT(*) prend les deux versions de T-1001 pour un doublon
def test_counting_rows_flags_versions_as_duplicates(db: duckdb.DuckDBPyConnection) -> None:
    assert db.execute(COUNT_ROWS_QUERY).fetchall() == [("UTI-AAA-1001",), ("UTI-AAA-1002",)]
