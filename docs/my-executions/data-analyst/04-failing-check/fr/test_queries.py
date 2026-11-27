"""The split by product and ratio points at one unit error, and the prediction confirms it."""

from pathlib import Path

import duckdb
import pytest

HERE = Path(__file__).parent

# Bien : la prédiction, toutes les IRS-K depuis le 2 juin sont en écart et aucune autre transaction n'a ce rapport
PREDICTION_QUERY = """
SELECT
    COUNT(*) FILTER (WHERE s.product_code = 'IRS-K') AS irs_k_trades,
    COUNT(*) FILTER (WHERE s.product_code = 'IRS-K' AND r.notional * 1000 = s.notional) AS irs_k_divided,
    COUNT(*) FILTER (WHERE s.product_code <> 'IRS-K' AND r.notional * 1000 = s.notional) AS others_divided
FROM source_trades s
JOIN reported_trades r ON r.trade_id = s.trade_id AND r.ack_status = 'ACK'
WHERE s.trade_date >= DATE '2026-06-02'
"""


# Exemple : une base en mémoire chargée avec le schéma et les données de l'exercice
@pytest.fixture
def db() -> duckdb.DuckDBPyConnection:
    connection = duckdb.connect()
    for name in ("schema.sql", "data.sql"):
        connection.execute((HERE / name).read_text(encoding="utf-8"))
    return connection


# Bien : deux signatures, un rapport constant de 1/1 000 sur IRS-K et un arrondi de change sur FXF-STD
def test_breaks_split_by_product_and_ratio(db: duckdb.DuckDBPyConnection) -> None:
    query = (HERE / "breaks_by_product.sql").read_text(encoding="utf-8")
    assert db.execute(query).fetchall() == [("IRS-K", 0.001, 5), ("FXF-STD", 0.9987, 3)]


# Bien : la cause est confirmée quand la prédiction se vérifie dans les deux sens
def test_prediction_confirms_the_unit_error(db: duckdb.DuckDBPyConnection) -> None:
    assert db.execute(PREDICTION_QUERY).fetchone() == (5, 5, 0)
