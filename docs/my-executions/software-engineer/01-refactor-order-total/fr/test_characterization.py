import pytest
from legacy import calc


# Bien : un cas par branche, avec la valeur que la fonction renvoie aujourd'hui
@pytest.mark.parametrize(
    ("order", "tier", "expected"),
    [
        ({"items": [{"price": 10, "qty": 2}]}, "gold", 25.08),
        ({"items": [{"price": 30, "qty": 2}]}, "silver", 64.8),
        ({"items": [{"price": 25, "qty": 2}]}, None, 60.0),
        ({"items": [{"price": 49.99, "qty": 1}]}, "bronze", 65.87),
        ({"items": []}, "gold", 0),
    ],
)
def test_current_behavior(order, tier, expected):
    assert calc(order, tier) == expected


# Bien : l'absence de commande lève toujours une erreur
def test_none_order_raises():
    with pytest.raises(Exception):  # noqa: B017
        calc(None, "gold")
