-- Example: test: the most used command, 20 runs by 4 teams, about 35 s, 1 failure
INSERT INTO cli_events (command, exit_code, duration_ms, cli_version, os, team, received_at)
SELECT
    'test',
    CASE WHEN i = 1 THEN 1 ELSE 0 END,
    30000 + i * 500,
    '1.8.0',
    'Linux',
    CASE i % 4 WHEN 0 THEN 'team-core' WHEN 1 THEN 'team-web' WHEN 2 THEN 'team-data' ELSE 'team-mobile' END,
    NOW() - i * INTERVAL '1 day'
FROM generate_series(1, 20) AS g(i);

-- Example: env-create: 10 runs by 2 teams, over 5 min, 2 failures
INSERT INTO cli_events (command, exit_code, duration_ms, cli_version, os, team, received_at)
SELECT
    'env-create',
    CASE WHEN i IN (3, 7) THEN 1 ELSE 0 END,
    300000 + i * 10000,
    '1.8.0',
    'Darwin',
    CASE i % 2 WHEN 0 THEN 'team-core' ELSE 'team-web' END,
    NOW() - i * INTERVAL '2 days'
FROM generate_series(1, 10) AS g(i);

-- Example: dashboard: 2 recent runs, and a 45-day-old failure outside the window
INSERT INTO cli_events (command, exit_code, duration_ms, cli_version, os, team, received_at) VALUES
    ('dashboard', 0, 900, '1.8.0', 'Linux', 'team-web', NOW() - INTERVAL '3 days'),
    ('dashboard', 0, 1000, '1.8.0', 'Linux', 'team-web', NOW() - INTERVAL '10 days'),
    ('dashboard', 1, 1200, '1.7.2', 'Linux', 'team-data', NOW() - INTERVAL '45 days');
