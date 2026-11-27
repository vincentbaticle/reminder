# Bien : chaque nombre porte un nom métier
DISCOUNT_BY_TIER = {"gold": 0.20, "silver": 0.10}
FREE_SHIPPING_THRESHOLD = 50
SHIPPING_FEE = 4.90
VAT_RATE = 0.20


# Bien : clauses de garde, puis un calcul qui se lit comme la règle métier
def order_total(order: dict | None, tier: str | None) -> float:
    if order is None:
        raise ValueError("order is required")
    if not order["items"]:
        return 0

    subtotal = items_subtotal(order["items"])
    discounted = subtotal * (1 - DISCOUNT_BY_TIER.get(tier, 0))
    with_shipping = discounted + shipping_fee(discounted)

    return round(with_shipping * (1 + VAT_RATE), 2)


# Bien : le sous-total extrait dans sa propre fonction
def items_subtotal(items: list[dict]) -> float:
    return sum(item["price"] * item["qty"] for item in items)


# Bien : la règle des frais de port, isolée et nommée
def shipping_fee(amount: float) -> float:
    return SHIPPING_FEE if amount < FREE_SHIPPING_THRESHOLD else 0
