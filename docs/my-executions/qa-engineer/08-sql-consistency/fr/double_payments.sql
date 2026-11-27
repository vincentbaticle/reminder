-- Bien : regrouper par commande, puis filtrer les groupes avec HAVING
SELECT p.order_id,
       COUNT(*)            AS successful_payments,
       SUM(p.amount_cents) AS total_paid_cents
FROM payments AS p
WHERE p.status = 'succeeded'
GROUP BY p.order_id
HAVING COUNT(*) > 1
ORDER BY successful_payments DESC;
