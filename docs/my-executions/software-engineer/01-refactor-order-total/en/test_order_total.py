import pytest
from order_total import order_total


# Example: the characterization tests, adapted to the new name, stay green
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
def test_same_values_as_before(order, tier, expected):
    assert order_total(order, tier) == expected


# Example: ValueError inherits from Exception, a caller that caught Exception keeps working
def test_missing_order_raises_a_value_error():
    with pytest.raises(ValueError, match="order is required"):
        order_total(None, "gold")
    assert issubclass(ValueError, Exception)
