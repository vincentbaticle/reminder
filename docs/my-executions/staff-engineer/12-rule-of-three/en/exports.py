# Good: the only truly common part, two parameters
def to_csv(header, rows):
    lines = [";".join(header)]
    lines += [";".join(str(value) for value in row) for row in rows]
    return "\n".join(lines)


# Good: each export keeps its columns readable
def export_refunds_csv(refunds):
    return to_csv(
        ["id", "date", "amount"],
        ([r.id, f"{r.refunded_at:%Y-%m-%d}", r.amount] for r in refunds),
    )
