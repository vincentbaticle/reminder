"""Tests for the MR size query, pilots against the comparison group."""

from pathlib import Path

import duckdb

HERE = Path(__file__).parent


# Example: loads the schema, the data and the query into an in-memory DuckDB database
def run_query() -> list[tuple]:
    """Return (cohort, month, median size, median hours) rows of mr_size.sql."""
    con = duckdb.connect()
    for name in ("schema.sql", "data.sql"):
        con.execute((HERE / name).read_text(encoding="utf-8"))
    rows = con.execute((HERE / "mr_size.sql").read_text(encoding="utf-8")).fetchall()
    return [(cohort, month.strftime("%Y-%m"), float(size), float(hours)) for cohort, month, size, hours in rows]


# Good: pilot MR size doubles after January, the comparison group stays stable
def test_pilots_and_comparison_side_by_side_month_by_month():
    """One row per cohort and month, the comparison group first in each month."""
    assert run_query() == [
        ("comparison", "2026-10", 110.0, 26.0),
        ("pilot", "2026-10", 120.0, 24.0),
        ("comparison", "2027-01", 115.0, 25.0),
        ("pilot", "2027-01", 260.0, 18.0),
        ("comparison", "2027-02", 112.0, 24.0),
        ("pilot", "2027-02", 280.0, 19.0),
    ]


# Good: the September MR is outside the period, otherwise it would crush the baseline
def test_rows_before_the_period_are_left_out():
    """No September month appears in the result."""
    assert all(month >= "2026-10" for _, month, _, _ in run_query())
