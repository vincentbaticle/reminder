-- Good: the idempotency key is the primary key
CREATE TABLE charges (
    idempotency_key TEXT PRIMARY KEY,
    order_id        TEXT    NOT NULL,
    amount_cents    INTEGER NOT NULL,
    status          TEXT    NOT NULL
);
-- Good: INSERT ... ON CONFLICT (idempotency_key) DO NOTHING, then read the row back and return its status
