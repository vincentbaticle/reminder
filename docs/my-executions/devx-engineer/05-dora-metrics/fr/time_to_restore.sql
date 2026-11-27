-- Bien : médiane en minutes, et les incidents encore ouverts restent visibles à part
SELECT
    service,
    PERCENTILE_CONT(0.5) WITHIN GROUP (
        ORDER BY EXTRACT(EPOCH FROM resolved_at - started_at) / 60
    ) AS median_time_to_restore_minutes,
    COUNT(*) FILTER (WHERE resolved_at IS NULL) AS open_incidents
FROM incidents
WHERE started_at >= NOW() - INTERVAL '90 days'
GROUP BY service;
