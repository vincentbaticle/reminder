-- Exemple : 100 100 commandes pour le gros client 123, une toutes les 3 minutes ;
-- les commandes 98431 et 98430 tombent à la même seconde, à la frontière de la page 2 001
INSERT INTO orders (id, customer_id, created_at, status)
WITH RECURSIVE seq (p) AS (
    SELECT 1
    UNION ALL
    SELECT p + 1 FROM seq WHERE p < 100100
)
SELECT
    198431 - p,
    123,
    CASE
        WHEN p = 100001 THEN TIMESTAMP '2026-03-14 10:22:05'
        ELSE TIMESTAMP '2026-03-14 10:22:05' + INTERVAL 3 * (100000 - p) MINUTE
    END,
    ELT(1 + p % 3, 'paid', 'shipped', 'delivered')
FROM seq;

-- Exemple : d'autres clients, pour que le filtre sur customer_id compte
INSERT INTO orders (id, customer_id, created_at, status)
WITH RECURSIVE seq (p) AS (
    SELECT 1
    UNION ALL
    SELECT p + 1 FROM seq WHERE p < 5000
)
SELECT 300000 + p, 1000 + p % 50, TIMESTAMP '2026-03-14 10:22:05' + INTERVAL p MINUTE, 'paid'
FROM seq;
