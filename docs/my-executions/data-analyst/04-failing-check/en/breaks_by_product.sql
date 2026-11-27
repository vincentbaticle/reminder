-- Good: the split of breaks by product and by ratio between the two amounts
SELECT
    s.product_code,
    ROUND(r.notional / NULLIF(s.notional, 0), 6) AS ratio,
    COUNT(*) AS breaks
FROM source_trades s
JOIN reported_trades r ON r.trade_id = s.trade_id AND r.ack_status = 'ACK'
WHERE s.trade_date >= DATE '2026-06-02'
  AND ABS(s.notional - r.notional) > 0.01
GROUP BY s.product_code, ratio
ORDER BY breaks DESC;
