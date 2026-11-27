CUSTOMERS = ["ada", "grace", "linus", "margaret"]


# Exemple : remplit les tables avec des commandes, des clients et des articles inventés
def create_orders(db, count: int, items_per_order: int) -> None:
    for customer_id, name in enumerate(CUSTOMERS, start=1):
        db.execute("INSERT INTO customers (id, name) VALUES (%s, %s)", (customer_id, name))
    for order_id in range(1, count + 1):
        customer_id = order_id % len(CUSTOMERS) + 1
        db.execute(
            "INSERT INTO orders (id, customer_id, total_cents) VALUES (%s, %s, %s)",
            (order_id, customer_id, 1000 + order_id),
        )
        for item in range(items_per_order):
            db.execute("INSERT INTO order_items (order_id, sku) VALUES (%s, %s)", (order_id, f"sku-{item}"))
