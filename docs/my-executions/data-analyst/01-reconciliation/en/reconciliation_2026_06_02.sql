-- Good: only accepted reports are matched, one per trade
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
-- Good: outer join, one status per row, a one-cent tolerance
classified AS (
    SELECT
        COALESCE(s.trade_id, a.trade_id) AS trade_id,
        CASE
            WHEN a.trade_id IS NULL THEN 'missing'
            WHEN s.trade_id IS NULL THEN 'extra'
            WHEN ABS(s.notional - a.notional) > 0.01 THEN 'notional break'
            WHEN s.counterparty_lei IS DISTINCT FROM a.counterparty_lei THEN 'LEI break'
            ELSE 'ok'
        END AS status,
        s.notional AS source_notional,
        a.notional AS reported_notional
    FROM source_day s
    FULL OUTER JOIN accepted a ON a.trade_id = s.trade_id
)
-- Example: the total per status, the first thing I show
SELECT status, COUNT(*) AS trades
FROM classified
GROUP BY status
ORDER BY trades DESC;
