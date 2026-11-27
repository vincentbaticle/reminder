-- À éviter : la base lit 100 050 entrées d'index pour en garder 50
SELECT id, customer_id, created_at, status FROM orders
WHERE customer_id = 123
ORDER BY created_at DESC, id DESC
LIMIT 50 OFFSET 100000;
