# Example: orders export, six readable lines
def export_orders_csv(orders):
    lines = ["id;date;total"]
    for order in orders:
        lines.append(f"{order.id};{order.created_at:%Y-%m-%d};{order.total}")
    return "\n".join(lines)


# Example: invoices export, almost identical, acceptable with two cases
def export_invoices_csv(invoices):
    lines = ["id;date;amount"]
    for invoice in invoices:
        lines.append(f"{invoice.id};{invoice.issued_at:%Y-%m-%d};{invoice.amount}")
    return "\n".join(lines)
