from app.pricing import price_cart


# Good: the billing module also goes through the interface
def invoice_line(quantities: dict[str, int]) -> str:
    return f"Total: {price_cart(quantities)} cents"
