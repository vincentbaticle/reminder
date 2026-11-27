from datetime import date, timedelta

import pytest
from booking.rules import validate_booking

TODAY = date(2026, 10, 23)


# Good: a helper that expresses each date relative to a fixed day
def d(days: int) -> date:
    return TODAY + timedelta(days=days)


# Good: one case per partition and per boundary value, each named by its id
@pytest.mark.parametrize(
    ("start", "end", "expected_error"),
    [
        pytest.param(d(-1), d(0), "start_in_past", id="start-yesterday"),
        pytest.param(d(0), d(0), None, id="start-today-1-day"),
        pytest.param(d(90), d(90), None, id="start-d90"),
        pytest.param(d(91), d(91), "too_far_ahead", id="start-d91"),
        pytest.param(d(5), d(4), "end_before_start", id="end-before-start"),
        pytest.param(d(1), d(14), None, id="duration-14-days"),
        pytest.param(d(1), d(15), "too_long", id="duration-15-days"),
    ],
)
def test_validate_booking(start, end, expected_error):
    errors = validate_booking(start, end, today=TODAY)

    if expected_error is None:
        assert errors == []
    else:
        assert expected_error in errors


# Good: a date-specific trap, with a fixed calendar day
def test_booking_across_leap_day_counts_29_february():
    errors = validate_booking(date(2028, 2, 20), date(2028, 3, 4), today=date(2028, 2, 1))

    assert errors == []
