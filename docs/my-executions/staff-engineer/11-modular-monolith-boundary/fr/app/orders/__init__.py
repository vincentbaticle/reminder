from app.pricing import price_cart


# Bien : le module commandes passe par l'interface du module tarifs
def order_total(quantities: dict[str, int]) -> int:
    return price_cart(quantities)
