from dataclasses import dataclass


# Example: a percentage discount coupon, active from a minimum amount
@dataclass(frozen=True)
class Coupon:
    code: str
    percent_off: int
    min_total_cents: int


# Example: the discount in whole cents, refused for a negative total
def apply_coupon(cart_total_cents: int, coupon: Coupon) -> int:
    if cart_total_cents < 0:
        raise ValueError("cart_total_cents must not be negative")
    if cart_total_cents < coupon.min_total_cents:
        return cart_total_cents
    return cart_total_cents - cart_total_cents * coupon.percent_off // 100
