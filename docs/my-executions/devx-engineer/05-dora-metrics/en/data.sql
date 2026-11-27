-- Example: orders-service: 4 successful production deployments in 90 days, plus a failure, a staging one and a too old one
INSERT INTO deployments (id, service, environment, commit_sha, deployed_at, status) VALUES
    (1, 'orders-service', 'production', 'a1', NOW() - INTERVAL '80 days', 'success'),
    (2, 'orders-service', 'production', 'a2', NOW() - INTERVAL '60 days', 'success'),
    (3, 'orders-service', 'production', 'a3', NOW() - INTERVAL '50 days', 'failed'),
    (4, 'orders-service', 'staging', 'a4', NOW() - INTERVAL '40 days', 'success'),
    (5, 'orders-service', 'production', 'a5', NOW() - INTERVAL '30 days', 'success'),
    (6, 'orders-service', 'production', 'a6', NOW() - INTERVAL '10 days', 'success'),
    (7, 'orders-service', 'production', 'a7', NOW() - INTERVAL '120 days', 'success'),
    (8, 'payments-service', 'production', 'b1', NOW() - INTERVAL '70 days', 'success'),
    (9, 'payments-service', 'production', 'b2', NOW() - INTERVAL '20 days', 'success');

-- Example: commits deployed within hours, and one commit left 30 days on a forgotten branch
INSERT INTO commits (sha, service, committed_at) VALUES
    ('a1', 'orders-service', NOW() - INTERVAL '80 days' - INTERVAL '2 hours'),
    ('a2', 'orders-service', NOW() - INTERVAL '60 days' - INTERVAL '4 hours'),
    ('a3', 'orders-service', NOW() - INTERVAL '50 days' - INTERVAL '1 hour'),
    ('a4', 'orders-service', NOW() - INTERVAL '40 days' - INTERVAL '1 hour'),
    ('a5', 'orders-service', NOW() - INTERVAL '30 days' - INTERVAL '6 hours'),
    ('a6', 'orders-service', NOW() - INTERVAL '40 days'),
    ('a7', 'orders-service', NOW() - INTERVAL '121 days'),
    ('b1', 'payments-service', NOW() - INTERVAL '70 days' - INTERVAL '1 hour'),
    ('b2', 'payments-service', NOW() - INTERVAL '20 days' - INTERVAL '3 hours');

-- Example: two incidents on the same deployment, one unlinked incident, one still open, one too old
INSERT INTO incidents (id, service, deployment_id, started_at, resolved_at) VALUES
    (1, 'orders-service', 2, NOW() - INTERVAL '59 days', NOW() - INTERVAL '59 days' + INTERVAL '30 minutes'),
    (2, 'orders-service', 2, NOW() - INTERVAL '58 days', NOW() - INTERVAL '58 days' + INTERVAL '90 minutes'),
    (3, 'orders-service', NULL, NOW() - INTERVAL '2 days', NULL),
    (4, 'payments-service', 9, NOW() - INTERVAL '19 days', NOW() - INTERVAL '19 days' + INTERVAL '45 minutes'),
    (5, 'payments-service', NULL, NOW() - INTERVAL '100 days', NOW() - INTERVAL '100 days' + INTERVAL '600 minutes');
