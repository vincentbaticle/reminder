-- Bien : le filtre de statut dans le ON, et COALESCE pour compter l'absence de paiement comme 0
SELECT o.id,
       o.total_cents,
       COALESCE(SUM(p.amount_cents), 0) AS paid_cents
FROM orders AS o
LEFT JOIN payments AS p
       ON p.order_id = o.id
      AND p.status = 'succeeded'
WHERE o.status = 'paid'
GROUP BY o.id, o.total_cents
HAVING COALESCE(SUM(p.amount_cents), 0) <> o.total_cents;
