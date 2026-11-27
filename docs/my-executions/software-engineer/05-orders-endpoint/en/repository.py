import os
from dataclasses import dataclass
from pathlib import Path

import psycopg

ORDERS_PAGE = Path(__file__).with_name("orders_page.sql").read_text(encoding="utf-8")


# Example: one row of the list, the date already in the ISO 8601 format of the contract
@dataclass(frozen=True)
class OrderRow:
    id: int
    status: str
    total_cents: int
    created_at: str


# Example: the repository that runs the pagination query, one connection per call to keep it simple
class OrderRepository:
    def page(self, customer_id: int, status: str | None, after: tuple[str, int] | None, limit: int) -> list[OrderRow]:
        after_created_at, after_id = after if after else (None, None)
        params = {
            "customer_id": customer_id,
            "status": status,
            "after_created_at": after_created_at,
            "after_id": after_id,
            "limit_plus_one": limit,
        }
        with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
            rows = conn.execute(ORDERS_PAGE, params).fetchall()
        return [OrderRow(id_, status_, total, created.isoformat()) for id_, status_, total, created in rows]


order_repository = OrderRepository()
