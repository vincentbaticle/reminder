"""Distinct users against the same weekday show the Android drop, the funnel places it at login on 5.0."""

from pathlib import Path

import duckdb
import pytest

HERE = Path(__file__).parent
MONDAY = "DATE '2026-11-16'"

# À éviter : la requête de la page, des événements comparés à la veille, rejouée pour montrer ce qu'elle cache
EVENTS_QUERY = """
SELECT CAST(event_time AS DATE) AS day, COUNT(*) AS events
FROM events
WHERE event_time >= CURRENT_DATE - INTERVAL '2 days'
GROUP BY 1
ORDER BY 1
"""


# Exemple : une base en mémoire chargée avec le schéma et les données de l'exercice
@pytest.fixture
def db() -> duckdb.DuckDBPyConnection:
    connection = duckdb.connect()
    for name in ("schema.sql", "data.sql"):
        connection.execute((HERE / name).read_text(encoding="utf-8"))
    return connection


# Exemple : la requête lit CURRENT_DATE, le test la fixe au lundi 16 novembre 2026, le jour de l'énoncé
def on_monday(sql: str) -> str:
    return sql.replace("CURRENT_DATE", MONDAY)


# Bien : seule Android baisse, d'environ 25 %, iOS et le web restent stables
def test_active_users_against_same_weekday(db: duckdb.DuckDBPyConnection) -> None:
    sql = on_monday((HERE / "active_users_by_platform.sql").read_text(encoding="utf-8"))
    assert db.execute(sql).fetchall() == [
        ("android", 330, 442.0, -25.3),
        ("ios", 301, 303.0, -0.7),
        ("web", 63, 63.0, 0.8),
    ]


# Bien : la connexion tombe de 92 % à 49 % sur la 5.0 seulement
def test_login_funnel_by_version(db: duckdb.DuckDBPyConnection) -> None:
    sql = (HERE / "login_funnel_by_version.sql").read_text(encoding="utf-8")
    assert db.execute(sql).fetchall() == [("4.9", 290, 267, 92.1), ("5.0", 300, 146, 48.7)]


# Bien : compter des événements contre la veille fait croire à une hausse le jour de la baisse
def test_counting_events_hides_the_drop(db: duckdb.DuckDBPyConnection) -> None:
    (_, saturday), (_, sunday) = db.execute(on_monday(EVENTS_QUERY)).fetchall()
    assert sunday > saturday
