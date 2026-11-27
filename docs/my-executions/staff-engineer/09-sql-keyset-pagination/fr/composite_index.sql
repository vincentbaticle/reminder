-- Bien : le filtre et le tri sont servis par le même index
CREATE INDEX idx_orders_customer_created
ON orders (customer_id, created_at);
