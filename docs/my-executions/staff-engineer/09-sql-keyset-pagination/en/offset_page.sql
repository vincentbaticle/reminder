-- Avoid: the database reads 100,050 index entries to keep 50
SELECT id, customer_id, created_at, status FROM orders
WHERE customer_id = 123
ORDER BY created_at DESC, id DESC
LIMIT 50 OFFSET 100000;
