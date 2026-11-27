import pytest
from late_fee import late_fee_cents


# Bien : un cas nommé par scénario, dont le bord exact du plafond
@pytest.mark.parametrize(
    ("days_late", "is_premium", "expected"),
    [
        pytest.param(0, False, 0, id="on time"),
        pytest.param(1, False, 50, id="one day"),
        pytest.param(3, False, 150, id="three days"),
        pytest.param(20, False, 1000, id="exactly the cap"),
        pytest.param(30, False, 1000, id="above the cap"),
        pytest.param(-2, False, 0, id="returned early"),
        pytest.param(30, True, 0, id="premium member"),
    ],
)
def test_late_fee(days_late, is_premium, expected):
    assert late_fee_cents(days_late, is_premium) == expected
