from orders.infrastructure.pdf import render_pdf


# À éviter : violation existante, figée dans ignore_imports
def invoice_pdf(order_id: str) -> bytes:
    return render_pdf(f"Facture {order_id}")
