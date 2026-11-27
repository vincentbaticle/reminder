-- Bien : seuls les déploiements réussis en production comptent
SELECT
    service,
    ROUND(COUNT(*) / (90 / 7.0), 1) AS deployments_per_week
FROM deployments
WHERE environment = 'production'
  AND status = 'success'
  AND deployed_at >= NOW() - INTERVAL '90 days'
GROUP BY service
ORDER BY deployments_per_week DESC;
