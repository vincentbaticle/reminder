"""Tests for the flaky test ranking query, fed by the collector."""

from datetime import UTC, datetime, timedelta
from pathlib import Path

import duckdb
from collector import parse_report

HERE = Path(__file__).parent
OWNERS = {"tests.test_orders": "team-core", "tests.test_refunds": "team-payments"}
PASS = '<testcase classname="{}" name="{}" time="0.1"/>'
FAIL = '<testcase classname="{}" name="{}" time="0.1"><failure message="assert 500 == 200"/></testcase>'


# Exemple : écrit un petit rapport JUnit, comme celui d'un pipeline
def write_report(path: Path, cases: list[str]) -> Path:
    """Write a JUnit XML report made of the given testcase elements."""
    path.write_text("<testsuite name=\"pytest\">" + "".join(cases) + "</testsuite>", encoding="utf-8")
    return path


# Exemple : charge les rapports avec le collecteur, puis lance la requête de classement
def rank(reports: list[tuple[Path, str, int, int]]) -> list[tuple]:
    """Insert (report, commit, pipeline, age in days) runs into test_runs and rank flaky tests."""
    con = duckdb.connect()
    con.execute((HERE / "schema.sql").read_text(encoding="utf-8"))
    for path, commit, pipeline, age_days in reports:
        run_at = datetime.now(UTC) - timedelta(days=age_days)
        for row in parse_report(path, commit, pipeline):
            owner = OWNERS[row.test_name.split("::")[0]]
            con.execute(
                "INSERT INTO test_runs VALUES (?, ?, ?, ?, ?, ?, ?)",
                [row.test_name, owner, row.commit_sha, row.pipeline_id, row.status, row.duration_s, run_at],
            )
    return con.execute((HERE / "flaky_tests.sql").read_text(encoding="utf-8")).fetchall()


# Bien : le test qui échoue puis réussit sur le même commit est classé, la vraie régression non
def test_only_failure_and_success_on_the_same_commit_is_flaky(tmp_path):
    """test_cancel flips on commit abc; test_refund fails twice on commit def, a regression."""
    refund_fail = FAIL.format("tests.test_refunds", "test_refund")
    rerun = write_report(
        tmp_path / "rerun.xml",
        [PASS.format("tests.test_orders", "test_create"), PASS.format("tests.test_orders", "test_cancel")],
    )
    regression = write_report(
        tmp_path / "regression.xml",
        [PASS.format("tests.test_orders", "test_create"), PASS.format("tests.test_orders", "test_cancel"), refund_fail],
    )

    rows = rank([
        (HERE / "report.xml", "abc", 101, 2),
        (rerun, "abc", 102, 2),
        (regression, "def", 103, 1),
        (regression, "def", 104, 1),
    ])

    assert [(name, team, run, flaky, float(pct)) for name, team, run, flaky, pct in rows] == [
        ("tests.test_orders::test_cancel", "team-core", 2, 1, 50.0),
    ]


# Bien : une instabilité vieille de plus de 14 jours sort du classement
def test_flakiness_older_than_14_days_is_ignored(tmp_path):
    """The same flip three weeks ago does not count any more."""
    rerun = write_report(
        tmp_path / "rerun.xml",
        [PASS.format("tests.test_orders", "test_create"), PASS.format("tests.test_orders", "test_cancel")],
    )

    assert rank([(HERE / "report.xml", "old", 90, 21), (rerun, "old", 91, 21)]) == []
