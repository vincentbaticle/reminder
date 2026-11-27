-- Bien : on ne rapproche que les déclarations acceptées, une seule par transaction
WITH accepted AS (
    SELECT DISTINCT ON (trade_id) trade_id, trade_date, counterparty_lei, notional
    FROM reported_trades
    WHERE trade_date = DATE '2026-06-02' AND ack_status = 'ACK'
    ORDER BY trade_id, received_at DESC
),
source_day AS (
    SELECT trade_id, trade_date, counterparty_lei, notional
    FROM source_trades
    WHERE trade_date = DATE '2026-06-02'
),
-- Bien : jointure externe, un statut par ligne, tolérance d'un centime
classified AS (
    SELECT
        COALESCE(s.trade_id, a.trade_id) AS trade_id,
        CASE
            WHEN a.trade_id IS NULL THEN 'manquante'
            WHEN s.trade_id IS NULL THEN 'en trop'
            WHEN ABS(s.notional - a.notional) > 0.01 THEN 'écart notionnel'
            WHEN s.counterparty_lei IS DISTINCT FROM a.counterparty_lei THEN 'écart LEI'
            ELSE 'ok'
        END AS status,
        s.notional AS source_notional,
        a.notional AS reported_notional
    FROM source_day s
    FULL OUTER JOIN accepted a ON a.trade_id = s.trade_id
)
-- Exemple : le total par statut, la première chose que je montre
SELECT status, COUNT(*) AS trades
FROM classified
GROUP BY status
ORDER BY trades DESC;
