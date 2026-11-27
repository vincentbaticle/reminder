-- Bien : médiane en heures, insensible aux quelques branches oubliées
SELECT
    d.service,
    PERCENTILE_CONT(0.5) WITHIN GROUP (
        ORDER BY EXTRACT(EPOCH FROM d.deployed_at - c.committed_at) / 3600
    ) AS median_lead_time_hours
FROM deployments AS d
JOIN commits AS c ON c.sha = d.commit_sha
WHERE d.environment = 'production'
  AND d.status = 'success'
  AND d.deployed_at >= NOW() - INTERVAL '90 days'
GROUP BY d.service;
