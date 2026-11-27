-- Bien : un déploiement relié à au moins un incident compte une seule fois
SELECT
    d.service,
    ROUND(
        100.0 * COUNT(DISTINCT i.deployment_id) / COUNT(DISTINCT d.id),
        1
    ) AS change_failure_rate_pct
FROM deployments AS d
LEFT JOIN incidents AS i ON i.deployment_id = d.id
WHERE d.environment = 'production'
  AND d.status = 'success'
  AND d.deployed_at >= NOW() - INTERVAL '90 days'
GROUP BY d.service;
