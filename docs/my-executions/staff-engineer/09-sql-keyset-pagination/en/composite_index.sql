-- Good: the filter and the sort are served by the same index
CREATE INDEX idx_orders_customer_created
ON orders (customer_id, created_at);
