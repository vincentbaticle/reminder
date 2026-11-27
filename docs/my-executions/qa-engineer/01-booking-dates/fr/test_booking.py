from datetime import date, timedelta

import pytest
from booking.rules import validate_booking

TODAY = date(2026, 10, 23)


# Bien : une aide qui exprime chaque date par rapport à un jour fixe
def d(days: int) -> date:
    return TODAY + timedelta(days=days)


# Bien : un cas par partition et par valeur limite, chacun nommé par son id
@pytest.mark.parametrize(
    ("start", "end", "expected_error"),
    [
        pytest.param(d(-1), d(0), "start_in_past", id="debut-hier"),
        pytest.param(d(0), d(0), None, id="debut-aujourdhui-1-jour"),
        pytest.param(d(90), d(90), None, id="debut-j90"),
        pytest.param(d(91), d(91), "too_far_ahead", id="debut-j91"),
        pytest.param(d(5), d(4), "end_before_start", id="fin-avant-debut"),
        pytest.param(d(1), d(14), None, id="duree-14-jours"),
        pytest.param(d(1), d(15), "too_long", id="duree-15-jours"),
    ],
)
def test_validate_booking(start, end, expected_error):
    errors = validate_booking(start, end, today=TODAY)

    if expected_error is None:
        assert errors == []
    else:
        assert expected_error in errors


# Bien : un piège propre aux dates, avec un jour du calendrier fixé
def test_booking_across_leap_day_counts_29_february():
    errors = validate_booking(date(2028, 2, 20), date(2028, 3, 4), today=date(2028, 2, 1))

    assert errors == []
