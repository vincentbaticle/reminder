-- À éviter : le filtre dans le WHERE supprime les lignes sans paiement et annule le LEFT JOIN
SELECT o.id, o.total_cents, SUM(p.amount_cents) AS paid_cents
FROM orders AS o
LEFT JOIN payments AS p ON p.order_id = o.id
WHERE o.status = 'paid'
  AND p.status = 'succeeded'
GROUP BY o.id, o.total_cents
HAVING SUM(p.amount_cents) <> o.total_cents;
