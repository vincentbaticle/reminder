from datetime import date

MAX_DAYS_AHEAD = 90
MAX_LENGTH_DAYS = 14


# Example: the PO's rules, with today injected so the tests do not depend on the calendar
def validate_booking(start: date, end: date, today: date) -> list[str]:
    errors = []
    if start < today:
        errors.append("start_in_past")
    if (start - today).days > MAX_DAYS_AHEAD:
        errors.append("too_far_ahead")
    if end < start:
        errors.append("end_before_start")
    elif (end - start).days + 1 > MAX_LENGTH_DAYS:
        errors.append("too_long")
    return errors
