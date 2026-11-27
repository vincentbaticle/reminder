"""Pre-submission data quality checks on the daily declarations file."""

import re

import pandas as pd

ALLOWED_CURRENCIES = frozenset({"EUR", "USD", "GBP", "JPY", "CHF"})
LEI_PATTERN = re.compile(r"^[A-Z0-9]{18}[0-9]{2}$")
LEI_MOD = 97
LEI_REMAINDER = 1


# Bien : la clé de contrôle du LEI, pas seulement sa longueur
def lei_is_valid(lei: object) -> bool:
    """Return True when the value is a LEI with valid ISO 7064 check digits."""
    if not isinstance(lei, str) or not LEI_PATTERN.match(lei):
        return False
    return int("".join(str(int(char, 36)) for char in lei)) % LEI_MOD == LEI_REMAINDER


# Bien : types explicites à la lecture, dates et montants convertis avec erreur visible
def load(path: str) -> pd.DataFrame:
    """Read the declarations with explicit types."""
    frame = pd.read_csv(path, dtype={"trade_id": "string", "counterparty_lei": "string", "currency": "string"})
    frame["notional"] = pd.to_numeric(frame["notional"], errors="coerce")
    frame["trade_date"] = pd.to_datetime(frame["trade_date"], format="%Y-%m-%d", errors="coerce")
    frame["maturity_date"] = pd.to_datetime(frame["maturity_date"], format="%Y-%m-%d", errors="coerce")
    return frame


# Bien : une règle par entrée, chaque règle renvoie le masque des lignes en écart
def run_checks(frame: pd.DataFrame) -> pd.DataFrame:
    """Return one row per (trade_id, broken rule)."""
    rules = {
        "LEI absent ou invalide": ~frame["counterparty_lei"].map(lei_is_valid, na_action=None).astype(bool),
        "devise non autorisée": ~frame["currency"].isin(ALLOWED_CURRENCIES).fillna(False),
        "notionnel absent ou non positif": ~(frame["notional"] > 0),
        "dates absentes ou incohérentes": ~(frame["maturity_date"] > frame["trade_date"]),
    }
    breaks = [
        pd.DataFrame({"trade_id": frame.loc[mask, "trade_id"], "rule": name})
        for name, mask in rules.items()
    ]
    return pd.concat(breaks, ignore_index=True)


if __name__ == "__main__":
    result = run_checks(load("declarations.csv"))
    print(result["rule"].value_counts())
    result.to_csv("breaks.csv", index=False)
