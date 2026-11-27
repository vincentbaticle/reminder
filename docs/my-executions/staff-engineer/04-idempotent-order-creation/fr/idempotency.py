import hashlib
import json
import sqlite3
from collections.abc import Callable
from typing import Any

RETRY_AFTER_SECONDS = 2

JsonDict = dict[str, Any]
Response = tuple[int, dict[str, str], JsonDict]
CreateOrder = Callable[[sqlite3.Connection, JsonDict], JsonDict]


# Bien : même empreinte pour deux JSON équivalents, quel que soit l'ordre des clés
def fingerprint(request: JsonDict) -> str:
    canonical = json.dumps(request, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode()).hexdigest()


# Bien : la clé est réservée avant la création, et libérée si la création échoue
def handle_create_order(
    db: sqlite3.Connection,
    customer_id: int,
    key: str,
    request: JsonDict,
    create_order: CreateOrder,
) -> Response:
    request_hash = fingerprint(request)

    try:
        with db:
            db.execute(
                "INSERT INTO idempotency_records"
                " (customer_id, idempotency_key, fingerprint, status, expires_at)"
                " VALUES (?, ?, ?, 'processing', datetime('now', '+24 hours'))",
                (customer_id, key, request_hash),
            )
    except sqlite3.IntegrityError:
        return replay(db, customer_id, key, request_hash)

    try:
        with db:
            order = create_order(db, request)
            db.execute(
                "UPDATE idempotency_records"
                " SET status = 'completed', response = ?"
                " WHERE customer_id = ? AND idempotency_key = ?",
                (json.dumps(order), customer_id, key),
            )
    except Exception:
        with db:
            db.execute(
                "DELETE FROM idempotency_records"
                " WHERE customer_id = ? AND idempotency_key = ?",
                (customer_id, key),
            )
        raise

    return 201, {}, order


# Bien : rejouer la réponse enregistrée, ou demander de réessayer plus tard
def replay(
    db: sqlite3.Connection, customer_id: int, key: str, request_hash: str
) -> Response:
    retry_later: Response = (
        409,
        {"Retry-After": str(RETRY_AFTER_SECONDS)},
        {"error": "Request in progress."},
    )
    row = db.execute(
        "SELECT fingerprint, status, response FROM idempotency_records"
        " WHERE customer_id = ? AND idempotency_key = ?",
        (customer_id, key),
    ).fetchone()

    if row is None:
        return retry_later
    stored_hash, status, response = row
    if stored_hash != request_hash:
        return 409, {}, {"error": "Key reused with another payload."}
    if status == "completed":
        return 201, {}, json.loads(response)
    return retry_later
