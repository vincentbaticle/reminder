-- Good: the database restarts from the last row seen and reads 50 entries
SELECT id, customer_id, created_at, status FROM orders
WHERE customer_id = 123
  AND (created_at < '2026-03-14 10:22:05'
       OR (created_at = '2026-03-14 10:22:05' AND id < 98431))
ORDER BY created_at DESC, id DESC
LIMIT 50;
