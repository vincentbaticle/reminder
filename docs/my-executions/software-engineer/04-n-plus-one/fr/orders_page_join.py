# Bien : la page de 50 commandes est choisie d'abord, puis jointe et comptée en une requête
ORDERS_PAGE = """
    WITH page AS (
        SELECT id, customer_id, total_cents
        FROM orders
        ORDER BY id DESC
        LIMIT %s
    )
    SELECT p.id, p.total_cents, c.name AS customer_name, COUNT(i.id) AS item_count
    FROM page p
    JOIN customers c ON c.id = p.customer_id
    LEFT JOIN order_items i ON i.order_id = p.id
    GROUP BY p.id, p.total_cents, c.name
    ORDER BY p.id DESC
"""


# Bien : un seul aller-retour, quelle que soit la taille de la page
def orders_page(conn, limit: int = 50) -> list[dict]:
    rows = conn.execute(ORDERS_PAGE, (limit,)).fetchall()
    return [
        {"id": row.id, "customer": row.customer_name,
         "total_cents": row.total_cents, "items": row.item_count}
        for row in rows
    ]
