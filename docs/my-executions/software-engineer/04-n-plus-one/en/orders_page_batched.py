# Good: three batched queries, their number no longer depends on the number of rows
def orders_page(conn, limit: int = 50) -> list[dict]:
    orders = conn.execute(
        "SELECT id, customer_id, total_cents FROM orders ORDER BY id DESC LIMIT %s",
        (limit,),
    ).fetchall()
    customer_ids = list({order.customer_id for order in orders})
    order_ids = [order.id for order in orders]

    names = dict(conn.execute(
        "SELECT id, name FROM customers WHERE id = ANY(%s)", (customer_ids,)
    ).fetchall())
    counts = dict(conn.execute(
        "SELECT order_id, COUNT(*) FROM order_items WHERE order_id = ANY(%s) GROUP BY order_id",
        (order_ids,),
    ).fetchall())

    return [
        {"id": order.id, "customer": names[order.customer_id],
         "total_cents": order.total_cents, "items": counts.get(order.id, 0)}
        for order in orders
    ]
