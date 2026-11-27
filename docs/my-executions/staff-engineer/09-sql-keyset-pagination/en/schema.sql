-- Example: the orders table, with the primary key and an index on customer_id alone
CREATE TABLE orders (
    id BIGINT PRIMARY KEY,
    customer_id BIGINT NOT NULL,
    created_at DATETIME NOT NULL,
    status VARCHAR(20) NOT NULL,
    INDEX idx_orders_customer (customer_id)
);
