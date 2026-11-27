-- Bien : pilotes et groupe de comparaison côte à côte, mois par mois
SELECT
    CASE WHEN team IN ('team-core', 'team-web', 'team-data', 'team-legacy')
         THEN 'pilote' ELSE 'comparaison' END AS cohort,
    DATE_TRUNC('month', merged_at) AS month,
    PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY lines_added + lines_deleted) AS median_mr_size,
    PERCENTILE_CONT(0.5) WITHIN GROUP (
        ORDER BY EXTRACT(EPOCH FROM merged_at - opened_at) / 3600
    ) AS median_hours_to_merge
FROM merge_requests
WHERE merged_at >= DATE '2026-10-01'
GROUP BY cohort, month
ORDER BY month, cohort;
