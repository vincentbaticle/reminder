-- Exemple : les deux tables de l'énoncé, sans clé étrangère, comme la base où le bug a eu lieu
CREATE TABLE orders (
    id          INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL,
    total_cents INTEGER NOT NULL,
    status      VARCHAR NOT NULL,
    created_at  TIMESTAMP NOT NULL
);

-- Exemple : order_id ne référence pas orders, donc un paiement orphelin peut exister
CREATE TABLE payments (
    id           INTEGER PRIMARY KEY,
    order_id     INTEGER NOT NULL,
    amount_cents INTEGER NOT NULL,
    status       VARCHAR NOT NULL,
    created_at   TIMESTAMP NOT NULL
);
