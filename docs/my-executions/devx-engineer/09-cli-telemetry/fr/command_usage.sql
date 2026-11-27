-- Bien : usage, étendue, durée au p95 et taux d'échec par commande, sur 30 jours
SELECT
    command,
    COUNT(*) AS runs,
    COUNT(DISTINCT team) AS teams,
    PERCENTILE_CONT(0.95) WITHIN GROUP (ORDER BY duration_ms) / 1000 AS p95_seconds,
    ROUND(100.0 * COUNT(*) FILTER (WHERE exit_code <> 0) / COUNT(*), 1) AS failure_pct
FROM cli_events
WHERE received_at >= NOW() - INTERVAL '30 days'
GROUP BY command
ORDER BY runs DESC;
