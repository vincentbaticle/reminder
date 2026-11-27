# Exemple : export des commandes, six lignes lisibles
def export_orders_csv(orders):
    lines = ["id;date;total"]
    for order in orders:
        lines.append(f"{order.id};{order.created_at:%Y-%m-%d};{order.total}")
    return "\n".join(lines)


# Exemple : export des factures, presque identique, acceptable à deux cas
def export_invoices_csv(invoices):
    lines = ["id;date;amount"]
    for invoice in invoices:
        lines.append(f"{invoice.id};{invoice.issued_at:%Y-%m-%d};{invoice.amount}")
    return "\n".join(lines)
