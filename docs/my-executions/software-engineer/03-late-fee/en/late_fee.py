# Good: amounts in integer cents, named constants
CENTS_PER_DAY = 50
CAP_CENTS = 1000


# Good: a pure function, premium and on-time return first, then the cap
def late_fee_cents(days_late: int, is_premium: bool) -> int:
    if is_premium or days_late <= 0:
        return 0
    return min(days_late * CENTS_PER_DAY, CAP_CENTS)
