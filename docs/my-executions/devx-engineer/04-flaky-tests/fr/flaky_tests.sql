-- Bien : un commit compte comme instable s'il a vu un échec et un succès du même test
WITH per_commit AS (
    SELECT
        test_name,
        owner_team,
        commit_sha,
        BOOL_OR(status = 'failed') AS has_failure,
        BOOL_OR(status = 'passed') AS has_success
    FROM test_runs
    WHERE run_at >= CURRENT_DATE - INTERVAL '14 days'
    GROUP BY test_name, owner_team, commit_sha
)
-- Bien : le taux rapporte les commits instables aux commits où le test a tourné
SELECT
    test_name,
    owner_team,
    COUNT(*) AS commits_run,
    COUNT(*) FILTER (WHERE has_failure AND has_success) AS flaky_commits,
    ROUND(
        100.0 * COUNT(*) FILTER (WHERE has_failure AND has_success) / COUNT(*),
        1
    ) AS flaky_pct
FROM per_commit
GROUP BY test_name, owner_team
HAVING COUNT(*) FILTER (WHERE has_failure AND has_success) > 0
ORDER BY flaky_commits DESC
LIMIT 20;
