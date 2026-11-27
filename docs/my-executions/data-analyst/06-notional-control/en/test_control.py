"""The notional accuracy check, run against the acceptance test cases of the page."""

from pathlib import Path

import duckdb
import pytest

HERE = Path(__file__).parent


# Example: the result of the check on the acceptance test data, keyed by trade
@pytest.fixture
def breaks() -> dict[str, tuple]:
    connection = duckdb.connect()
    for name in ("schema.sql", "data.sql", "ctrl_emir_notional_accuracy.sql"):
        rows = connection.execute((HERE / name).read_text(encoding="utf-8")).fetchall()
    return {row[0]: row for row in rows}


# Good: one case per row of the acceptance test table, with the expected result written first
@pytest.mark.parametrize(
    ("trade_id", "flagged"),
    [
        pytest.param("T-3001", True, id="positive-unit-error"),
        pytest.param("T-3002", True, id="positive-different-currency"),
        pytest.param("T-3008", False, id="negative-clean-row"),
        pytest.param("T-3003", False, id="boundary-one-cent"),
        pytest.param("T-3004", True, id="boundary-two-cents"),
        pytest.param("T-3005", True, id="boundary-zero-source-different-report"),
        pytest.param("T-3006", False, id="boundary-zero-source-same-report"),
        pytest.param("T-3007", False, id="out-of-population-termination"),
        pytest.param("T-3009", False, id="out-of-scope-no-source"),
    ],
)
def test_acceptance_case(breaks: dict[str, tuple], trade_id: str, flagged: bool) -> None:
    assert (trade_id in breaks) is flagged


# Good: the ratio guides the investigation, and a zero source notional causes no division error
def test_ratio_column(breaks: dict[str, tuple]) -> None:
    assert breaks["T-3001"][5] == 0.001
    assert breaks["T-3005"][5] is None
