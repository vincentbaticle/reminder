"""Tests for the four DORA metric queries on a small invented history."""

from pathlib import Path

import duckdb
import pytest

HERE = Path(__file__).parent


# Exemple : charge le schéma et les données, puis lance une requête de métrique
def metric(query_file: str) -> dict[str, tuple]:
    """Return the rows of one query, keyed by service."""
    con = duckdb.connect()
    for name in ("schema.sql", "data.sql"):
        con.execute((HERE / name).read_text(encoding="utf-8"))
    rows = con.execute((HERE / query_file).read_text(encoding="utf-8")).fetchall()
    return {service: tuple(rest) for service, *rest in rows}


# Bien : seuls les déploiements réussis en production des 90 derniers jours comptent
def test_deployment_frequency_counts_successful_production_deployments():
    """orders-service: 4 deployments in 90 days, payments-service: 2."""
    rows = metric("deployment_frequency.sql")

    assert list(rows) == ["orders-service", "payments-service"]
    assert float(rows["orders-service"][0]) == round(4 / (90 / 7), 1)
    assert float(rows["payments-service"][0]) == round(2 / (90 / 7), 1)


# Bien : la médiane reste à 5 h malgré le commit de 30 jours, une moyenne dépasserait 180 h
def test_lead_time_median_ignores_the_forgotten_branch():
    """Lead times 2, 4, 6 and 720 hours give a median of 5 hours."""
    rows = metric("lead_time.sql")

    assert rows["orders-service"][0] == pytest.approx(5.0, abs=0.01)
    assert rows["payments-service"][0] == pytest.approx(2.0, abs=0.01)


# Bien : deux incidents sur le même déploiement le comptent une fois, l'incident non relié est perdu
def test_change_failure_rate_counts_each_deployment_once():
    """orders-service: 1 failing deployment out of 4, payments-service: 1 out of 2."""
    rows = metric("change_failure_rate.sql")

    assert float(rows["orders-service"][0]) == 25.0
    assert float(rows["payments-service"][0]) == 50.0


# Bien : l'incident ouvert ne fausse pas la médiane, il est compté à part
def test_time_to_restore_keeps_open_incidents_apart():
    """orders-service: median of 30 and 90 minutes, one incident still open."""
    rows = metric("time_to_restore.sql")

    median, open_incidents = rows["orders-service"]
    assert median == pytest.approx(60.0, abs=0.01)
    assert open_incidents == 1
    assert rows["payments-service"][0] == pytest.approx(45.0, abs=0.01)
    assert rows["payments-service"][1] == 0
