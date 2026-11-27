GRID_CENTS = {"book-42": 1250, "pen-7": 500}


# Exemple : le détail interne, une remise de 10 % à partir de 10 articles
def apply_grid(sku: str, quantity: int) -> int:
    total = GRID_CENTS[sku] * quantity
    return total * 9 // 10 if quantity >= 10 else total
