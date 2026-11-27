"""Tests for the four DORA metric queries on a small invented history."""

from pathlib import Path

import duckdb
import pytest

HERE = Path(__file__).parent


# Example: loads the schema and the data, then runs one metric query
def metric(query_file: str) -> dict[str, tuple]:
    """Return the rows of one query, keyed by service."""
    con = duckdb.connect()
    for name in ("schema.sql", "data.sql"):
        con.execute((HERE / name).read_text(encoding="utf-8"))
    rows = con.execute((HERE / query_file).read_text(encoding="utf-8")).fetchall()
    return {service: tuple(rest) for service, *rest in rows}


# Good: only successful production deployments of the last 90 days count
def test_deployment_frequency_counts_successful_production_deployments():
    """orders-service: 4 deployments in 90 days, payments-service: 2."""
    rows = metric("deployment_frequency.sql")

    assert list(rows) == ["orders-service", "payments-service"]
    assert float(rows["orders-service"][0]) == round(4 / (90 / 7), 1)
    assert float(rows["payments-service"][0]) == round(2 / (90 / 7), 1)


# Good: the median stays at 5 h despite the 30-day commit, a mean would exceed 180 h
def test_lead_time_median_ignores_the_forgotten_branch():
    """Lead times 2, 4, 6 and 720 hours give a median of 5 hours."""
    rows = metric("lead_time.sql")

    assert rows["orders-service"][0] == pytest.approx(5.0, abs=0.01)
    assert rows["payments-service"][0] == pytest.approx(2.0, abs=0.01)


# Good: two incidents on the same deployment count it once, the unlinked incident is lost
def test_change_failure_rate_counts_each_deployment_once():
    """orders-service: 1 failing deployment out of 4, payments-service: 1 out of 2."""
    rows = metric("change_failure_rate.sql")

    assert float(rows["orders-service"][0]) == 25.0
    assert float(rows["payments-service"][0]) == 50.0


# Good: the open incident does not skew the median, it is counted apart
def test_time_to_restore_keeps_open_incidents_apart():
    """orders-service: median of 30 and 90 minutes, one incident still open."""
    rows = metric("time_to_restore.sql")

    median, open_incidents = rows["orders-service"]
    assert median == pytest.approx(60.0, abs=0.01)
    assert open_incidents == 1
    assert rows["payments-service"][0] == pytest.approx(45.0, abs=0.01)
    assert rows["payments-service"][1] == 0
