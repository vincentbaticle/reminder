-- Bien : la clé de rapprochement est unique dans la table des déclarations, sinon la jointure multiplie les lignes
SELECT trade_id, COUNT(*) AS declarations
FROM reported_trades
WHERE trade_date = DATE '2026-06-02'
GROUP BY trade_id
HAVING COUNT(*) > 1;
