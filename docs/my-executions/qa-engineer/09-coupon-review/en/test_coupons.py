import pytest
from shop.coupons import Coupon, apply_coupon

TEN_PERCENT = Coupon(code="SUMMER", percent_off=10, min_total_cents=2_000)


# Good: exact values, threshold tested at its boundary, one case per row
@pytest.mark.parametrize(
    ("total_cents", "expected_cents"),
    [
        pytest.param(10_000, 9_000, id="ten-percent-off"),
        pytest.param(2_000, 1_800, id="exact-minimum-threshold"),
        pytest.param(1_999, 1_999, id="below-threshold-no-discount"),
    ],
)
def test_apply_coupon_amount(total_cents, expected_cents):
    assert apply_coupon(total_cents, TEN_PERCENT) == expected_cents


# Good: pytest.raises fails if the exception is not raised
def test_apply_coupon_rejects_negative_total():
    with pytest.raises(ValueError):
        apply_coupon(-1, TEN_PERCENT)
