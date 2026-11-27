# Bien : la seule partie vraiment commune, deux paramètres
def to_csv(header, rows):
    lines = [";".join(header)]
    lines += [";".join(str(value) for value in row) for row in rows]
    return "\n".join(lines)


# Bien : chaque export garde ses colonnes lisibles
def export_refunds_csv(refunds):
    return to_csv(
        ["id", "date", "amount"],
        ([r.id, f"{r.refunded_at:%Y-%m-%d}", r.amount] for r in refunds),
    )
