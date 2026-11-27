GRID_CENTS = {"book-42": 1250, "pen-7": 500}


# Example: the internal detail, a 10% discount from 10 items
def apply_grid(sku: str, quantity: int) -> int:
    total = GRID_CENTS[sku] * quantity
    return total * 9 // 10 if quantity >= 10 else total
