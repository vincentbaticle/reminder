from app.pricing import price_cart


# Bien : le module facturation passe lui aussi par l'interface
def invoice_line(quantities: dict[str, int]) -> str:
    return f"Total: {price_cart(quantities)} cents"
