-- Good: the matching key is unique in the reports table, otherwise the join multiplies rows
SELECT trade_id, COUNT(*) AS reports
FROM reported_trades
WHERE trade_date = DATE '2026-06-02'
GROUP BY trade_id
HAVING COUNT(*) > 1;
