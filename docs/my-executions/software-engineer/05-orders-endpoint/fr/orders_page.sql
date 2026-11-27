-- Bien : filtre par client, statut optionnel, curseur (created_at, id), une ligne de plus que la limite
SELECT id, status, total_cents, created_at
FROM orders
WHERE customer_id = %(customer_id)s
  AND (%(status)s::text IS NULL OR status = %(status)s)
  AND (%(after_created_at)s::timestamptz IS NULL
       OR (created_at, id) < (%(after_created_at)s, %(after_id)s))
ORDER BY created_at DESC, id DESC
LIMIT %(limit_plus_one)s;
