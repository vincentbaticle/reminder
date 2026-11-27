"""The notional accuracy check, run against the acceptance test cases of the page."""

from pathlib import Path

import duckdb
import pytest

HERE = Path(__file__).parent


# Exemple : le résultat du contrôle sur les données de recette, indexé par transaction
@pytest.fixture
def breaks() -> dict[str, tuple]:
    connection = duckdb.connect()
    for name in ("schema.sql", "data.sql", "ctrl_emir_notional_accuracy.sql"):
        rows = connection.execute((HERE / name).read_text(encoding="utf-8")).fetchall()
    return {row[0]: row for row in rows}


# Bien : un cas par ligne du tableau de recette, avec l'attendu écrit avant
@pytest.mark.parametrize(
    ("trade_id", "flagged"),
    [
        pytest.param("T-3001", True, id="positif-erreur-unite"),
        pytest.param("T-3002", True, id="positif-devise-differente"),
        pytest.param("T-3008", False, id="negatif-ligne-propre"),
        pytest.param("T-3003", False, id="limite-un-centime"),
        pytest.param("T-3004", True, id="limite-deux-centimes"),
        pytest.param("T-3005", True, id="limite-source-nulle-declare-different"),
        pytest.param("T-3006", False, id="limite-source-nulle-declare-identique"),
        pytest.param("T-3007", False, id="hors-population-fin-de-contrat"),
        pytest.param("T-3009", False, id="hors-perimetre-sans-source"),
    ],
)
def test_acceptance_case(breaks: dict[str, tuple], trade_id: str, flagged: bool) -> None:
    assert (trade_id in breaks) is flagged


# Bien : le rapport oriente l'enquête, et un notionnel source nul ne fait pas d'erreur de division
def test_ratio_column(breaks: dict[str, tuple]) -> None:
    assert breaks["T-3001"][5] == 0.001
    assert breaks["T-3005"][5] is None
