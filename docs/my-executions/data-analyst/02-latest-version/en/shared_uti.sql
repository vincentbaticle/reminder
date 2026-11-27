-- Good: a UTI must point to a single trade, so we count distinct trades
SELECT uti, COUNT(DISTINCT trade_id) AS trades, STRING_AGG(DISTINCT trade_id, ', ' ORDER BY trade_id) AS trade_ids
FROM trade_events
GROUP BY uti
HAVING COUNT(DISTINCT trade_id) > 1;
