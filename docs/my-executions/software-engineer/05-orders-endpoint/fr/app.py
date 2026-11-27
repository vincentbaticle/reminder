import base64
import json
from datetime import datetime

from auth import current_customer_id
from fastapi import FastAPI, Query, Request
from fastapi.responses import JSONResponse
from repository import order_repository

app = FastAPI()
MAX_LIMIT = 200
ALLOWED_STATUSES = {"pending", "paid", "shipped", "cancelled"}


# Bien : une seule exception métier porte tout ce qu'il faut pour une réponse Problem Details
class ProblemError(Exception):
    def __init__(self, status: int, slug: str, title: str, detail: str) -> None:
        super().__init__(detail)
        self.status, self.slug, self.title, self.detail = status, slug, title, detail


# Bien : un gestionnaire unique traduit l'exception au format application/problem+json
@app.exception_handler(ProblemError)
async def problem_handler(request: Request, exc: ProblemError) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status,
        media_type="application/problem+json",
        content={
            "type": f"https://my-api.example.com/problems/{exc.slug}",
            "title": exc.title,
            "status": exc.status,
            "detail": exc.detail,
            "instance": request.url.path,
        },
    )


# Bien : un curseur opaque, que le mobile ne construit pas lui-même
def encode_cursor(created_at: str, order_id: int) -> str:
    raw = json.dumps({"c": created_at, "i": order_id}).encode()
    return base64.urlsafe_b64encode(raw).decode()


# Bien : un curseur illisible, ou dont la date est invalide, donne un 400 clair, pas une erreur 500
def decode_cursor(cursor: str) -> tuple[str, int]:
    try:
        data = json.loads(base64.urlsafe_b64decode(cursor.encode()))
        return datetime.fromisoformat(data["c"]).isoformat(), int(data["i"])
    except (ValueError, KeyError, TypeError) as exc:
        raise ProblemError(400, "invalid-cursor", "Invalid cursor", "The cursor is malformed.") from exc


# Bien : autorisation d'abord, validation, puis une ligne de plus pour savoir s'il y a une suite
@app.get("/customers/{customer_id}/orders")
def list_orders(
    customer_id: int,
    request: Request,
    status: str | None = None,
    limit: int = Query(20, ge=1, le=MAX_LIMIT),
    cursor: str | None = None,
):
    if current_customer_id(request) != customer_id:
        raise ProblemError(404, "not-found", "Customer not found", "No such customer.")
    if status is not None and status not in ALLOWED_STATUSES:
        raise ProblemError(422, "validation-error", "Invalid status", f"Unknown status: {status}")

    after = decode_cursor(cursor) if cursor else None
    rows = order_repository.page(customer_id, status, after, limit + 1)

    has_more = len(rows) > limit
    rows = rows[:limit]
    next_cursor = encode_cursor(rows[-1].created_at, rows[-1].id) if has_more else None

    return {
        "items": [
            {"id": row.id, "status": row.status, "total_cents": row.total_cents,
             "created_at": row.created_at}
            for row in rows
        ],
        "next_cursor": next_cursor,
    }
