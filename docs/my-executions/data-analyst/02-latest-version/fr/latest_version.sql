-- Bien : un rang par transaction, tri stable par version puis horodatage
WITH ranked AS (
    SELECT
        e.*,
        ROW_NUMBER() OVER (
            PARTITION BY trade_id
            ORDER BY version DESC, event_ts DESC
        ) AS rn
    FROM trade_events e
)
SELECT trade_id, version, event, notional, uti
FROM ranked
WHERE rn = 1
  AND event <> 'TERM';
