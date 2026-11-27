DROP TABLE IF EXISTS order_items, orders, customers;

CREATE TABLE customers (
    id   bigint PRIMARY KEY,
    name text NOT NULL
);

CREATE TABLE orders (
    id          bigint PRIMARY KEY,
    customer_id bigint NOT NULL REFERENCES customers (id),
    total_cents integer NOT NULL
);

CREATE TABLE order_items (
    id       bigserial PRIMARY KEY,
    order_id bigint NOT NULL REFERENCES orders (id),
    sku      text NOT NULL
);

CREATE INDEX order_items_order_id_idx ON order_items (order_id);
