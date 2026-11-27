-- Exemple : les 50 dernières commandes d'un client
SELECT id, customer_id, created_at, status
FROM orders
WHERE customer_id = 123
ORDER BY created_at DESC
LIMIT 50;
