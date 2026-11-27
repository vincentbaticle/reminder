from app.pricing import price_cart


# Good: the orders module goes through the interface of the pricing module
def order_total(quantities: dict[str, int]) -> int:
    return price_cart(quantities)
