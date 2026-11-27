from app.pricing.internal import apply_grid


# Good: the only entry point of the pricing module
def price_cart(quantities: dict[str, int]) -> int:
    return sum(apply_grid(sku, quantity) for sku, quantity in quantities.items())
