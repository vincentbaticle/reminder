DROP TABLE IF EXISTS orders;

CREATE TABLE orders (
    id           bigint PRIMARY KEY,
    status       text NOT NULL CHECK (status IN ('pending', 'paying', 'payment_failed', 'paid')),
    amount_cents integer NOT NULL,
    card_token   text NOT NULL
);
