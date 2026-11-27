import pytest
from shop.coupons import Coupon, apply_coupon

TEN_PERCENT = Coupon(code="SUMMER", percent_off=10, min_total_cents=2_000)


# Bien : valeurs exactes, seuil testé à sa limite, un cas par ligne
@pytest.mark.parametrize(
    ("total_cents", "expected_cents"),
    [
        pytest.param(10_000, 9_000, id="remise-10-pourcent"),
        pytest.param(2_000, 1_800, id="seuil-minimum-exact"),
        pytest.param(1_999, 1_999, id="sous-le-seuil-pas-de-remise"),
    ],
)
def test_apply_coupon_amount(total_cents, expected_cents):
    assert apply_coupon(total_cents, TEN_PERCENT) == expected_cents


# Bien : pytest.raises échoue si l'exception n'est pas levée
def test_apply_coupon_rejects_negative_total():
    with pytest.raises(ValueError):
        apply_coupon(-1, TEN_PERCENT)
