-- Good: the population is today's outgoing reports, the output carries what the investigation needs without another query
SELECT
    d.trade_id,
    d.action_type,
    s.product_code,
    s.notional AS source_notional,
    d.notional AS declared_notional,
    ROUND(d.notional / NULLIF(s.notional, 0), 6) AS ratio
FROM declarations_to_send d
JOIN source_trades s ON s.trade_id = d.trade_id
WHERE d.action_type IN ('NEWT', 'MODI', 'CORR')
  AND (s.currency <> d.currency OR ABS(s.notional - d.notional) > 0.01);
