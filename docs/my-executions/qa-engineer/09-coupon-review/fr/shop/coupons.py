from dataclasses import dataclass


# Exemple : un coupon de réduction en pourcentage, actif à partir d'un montant minimum
@dataclass(frozen=True)
class Coupon:
    code: str
    percent_off: int
    min_total_cents: int


# Exemple : la remise en centimes entiers, refusée pour un total négatif
def apply_coupon(cart_total_cents: int, coupon: Coupon) -> int:
    if cart_total_cents < 0:
        raise ValueError("cart_total_cents must not be negative")
    if cart_total_cents < coupon.min_total_cents:
        return cart_total_cents
    return cart_total_cents - cart_total_cents * coupon.percent_off // 100
