# Good: a dedicated exception tells the caller the payment is already in progress
class PaymentInProgress(Exception):
    """The order is already being paid or already paid."""


# Good: the database lets only one request go from pending to paying, then the provider call
def pay_order(conn, gateway, order_id: int) -> None:
    with conn.transaction():
        claimed = conn.execute(
            "UPDATE orders SET status = 'paying' "
            "WHERE id = %s AND status IN ('pending', 'payment_failed') "
            "RETURNING amount_cents, card_token",
            (order_id,),
        ).fetchone()
    if claimed is None:
        raise PaymentInProgress(order_id)

    try:
        gateway.charge(
            claimed.card_token,
            claimed.amount_cents,
            idempotency_key=f"order-{order_id}",
        )
    except gateway.DeclinedError:
        conn.execute("UPDATE orders SET status = 'payment_failed' WHERE id = %s", (order_id,))
        raise

    conn.execute("UPDATE orders SET status = 'paid' WHERE id = %s", (order_id,))
