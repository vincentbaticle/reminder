-- Example: the two tables of the statement, without a foreign key, like the database where the bug happened
CREATE TABLE orders (
    id          INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL,
    total_cents INTEGER NOT NULL,
    status      VARCHAR NOT NULL,
    created_at  TIMESTAMP NOT NULL
);

-- Example: order_id does not reference orders, so an orphan payment can exist
CREATE TABLE payments (
    id           INTEGER PRIMARY KEY,
    order_id     INTEGER NOT NULL,
    amount_cents INTEGER NOT NULL,
    status       VARCHAR NOT NULL,
    created_at   TIMESTAMP NOT NULL
);
