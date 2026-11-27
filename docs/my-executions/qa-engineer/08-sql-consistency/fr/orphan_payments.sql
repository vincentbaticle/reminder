-- Bien : LEFT JOIN puis IS NULL pour trouver ce qui manque de l'autre côté
SELECT p.id, p.order_id, p.amount_cents, p.created_at
FROM payments AS p
LEFT JOIN orders AS o ON o.id = p.order_id
WHERE o.id IS NULL;
