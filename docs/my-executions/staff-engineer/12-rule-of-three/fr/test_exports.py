from dataclasses import dataclass
from datetime import date

from before import export_invoices_csv, export_orders_csv
from exports import export_refunds_csv, to_csv


# Exemple : les trois objets métier, réduits aux champs exportés
@dataclass
class Order:
    id: int
    created_at: date
    total: int


@dataclass
class Invoice:
    id: int
    issued_at: date
    amount: int


@dataclass
class Refund:
    id: int
    refunded_at: date
    amount: int


ORDERS = [Order(1, date(2026, 3, 14), 3000), Order(2, date(2026, 3, 15), 500)]
INVOICES = [Invoice(10, date(2026, 3, 16), 3000)]
REFUNDS = [Refund(20, date(2026, 3, 18), 500), Refund(21, date(2026, 3, 19), 1250)]


# Bien : le nouvel export des remboursements a le même format que les deux autres
def test_refunds_export():
    assert export_refunds_csv(REFUNDS) == "id;date;amount\n20;2026-03-18;500\n21;2026-03-19;1250"


# Bien : to_csv reproduit exactement les deux exports existants, la factorisation ne change rien
def test_to_csv_matches_the_existing_exports():
    orders = to_csv(["id", "date", "total"], ([o.id, f"{o.created_at:%Y-%m-%d}", o.total] for o in ORDERS))
    invoices = to_csv(["id", "date", "amount"], ([i.id, f"{i.issued_at:%Y-%m-%d}", i.amount] for i in INVOICES))

    assert orders == export_orders_csv(ORDERS)
    assert invoices == export_invoices_csv(INVOICES)


# Bien : sans ligne, l'export garde son en-tête
def test_empty_export_keeps_the_header():
    assert export_refunds_csv([]) == "id;date;amount"
