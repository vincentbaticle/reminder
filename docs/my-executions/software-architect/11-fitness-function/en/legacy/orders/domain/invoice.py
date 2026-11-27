from orders.infrastructure.pdf import render_pdf


# Avoid: existing violation, frozen in ignore_imports
def invoice_pdf(order_id: str) -> bytes:
    return render_pdf(f"Invoice {order_id}")
