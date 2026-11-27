"""Each rule catches its broken case and stays silent on a clean row."""

from pathlib import Path

import pandas as pd
from checks import load, run_checks

VALID_LEI = "506700GE1G29325QX363"


# Bien : une ligne propre et une ligne cassée par règle, le résultat attendu écrit à la main
def test_each_rule_catches_its_case() -> None:
    frame = pd.DataFrame({
        "trade_id": pd.array(["ok", "bad-lei", "bad-ccy", "bad-notional", "bad-dates"], dtype="string"),
        "counterparty_lei": pd.array(
            [VALID_LEI, "506700GE1G29325QX364", VALID_LEI, VALID_LEI, VALID_LEI], dtype="string"
        ),
        "currency": pd.array(["EUR", "EUR", "EURO", "EUR", "EUR"], dtype="string"),
        "notional": [1_000_000.0, 1_000_000.0, 1_000_000.0, None, 1_000_000.0],
        "trade_date": pd.to_datetime(["2026-06-02"] * 5),
        "maturity_date": pd.to_datetime(["2031-06-02"] * 4 + ["2026-06-01"]),
    })
    result = run_checks(frame)
    assert set(zip(result["trade_id"], result["rule"], strict=True)) == {
        ("bad-lei", "LEI absent ou invalide"),
        ("bad-ccy", "devise non autorisée"),
        ("bad-notional", "notionnel absent ou non positif"),
        ("bad-dates", "dates absentes ou incohérentes"),
    }


# Bien : le fichier lu tel qu'il arrive, zéros des identifiants gardés, cellules vides et date impossible signalées
def test_load_keeps_identifiers_and_flags_empty_cells(tmp_path: Path) -> None:
    csv = tmp_path / "declarations.csv"
    csv.write_text(
        "trade_id,counterparty_lei,currency,notional,trade_date,maturity_date\n"
        f"007,{VALID_LEI},EUR,0,2026-06-02,2031-06-02\n"
        "008,,USD,,2026-06-02,2026-02-30\n",
        encoding="utf-8",
    )
    frame = load(str(csv))
    breaks = run_checks(frame)
    assert list(frame["trade_id"]) == ["007", "008"]
    assert sorted(zip(breaks["trade_id"], breaks["rule"], strict=True)) == [
        ("007", "notionnel absent ou non positif"),
        ("008", "LEI absent ou invalide"),
        ("008", "dates absentes ou incohérentes"),
        ("008", "notionnel absent ou non positif"),
    ]
