-- Bien : un UTI doit désigner une seule transaction, on compte les transactions distinctes
SELECT uti, COUNT(DISTINCT trade_id) AS trades, STRING_AGG(DISTINCT trade_id, ', ' ORDER BY trade_id) AS trade_ids
FROM trade_events
GROUP BY uti
HAVING COUNT(DISTINCT trade_id) > 1;
