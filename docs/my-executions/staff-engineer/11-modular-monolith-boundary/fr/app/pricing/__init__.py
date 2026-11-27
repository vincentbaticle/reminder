from app.pricing.internal import apply_grid


# Bien : la seule porte d'entrée du module tarifs
def price_cart(quantities: dict[str, int]) -> int:
    return sum(apply_grid(sku, quantity) for sku, quantity in quantities.items())
