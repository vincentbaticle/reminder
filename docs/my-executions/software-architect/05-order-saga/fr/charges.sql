-- Bien : la clé d'idempotence est la clé primaire
CREATE TABLE charges (
    idempotency_key TEXT PRIMARY KEY,
    order_id        TEXT    NOT NULL,
    amount_cents    INTEGER NOT NULL,
    status          TEXT    NOT NULL
);
-- Bien : INSERT ... ON CONFLICT (idempotency_key) DO NOTHING, puis relire la ligne et renvoyer son statut
