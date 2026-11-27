-- Example: the number of users per day, event, platform and version, one hundredth of the figures of the page;
-- the four previous Sundays, Saturday 14 and Sunday 15 November 2026
INSERT INTO events
SELECT
    d.platform || '-' || CAST(d.first_user + g.i AS text),
    d.event_name,
    d.day + INTERVAL '19 hours' + g.i * INTERVAL '1 second',
    d.platform,
    d.app_version
FROM (VALUES
    (DATE '2026-10-18', 'recipe_opened',   'android', '4.9',      0, 442),
    (DATE '2026-10-25', 'recipe_opened',   'android', '4.9',      0, 442),
    (DATE '2026-11-01', 'recipe_opened',   'android', '4.9',      0, 442),
    (DATE '2026-11-08', 'recipe_opened',   'android', '4.9',      0, 442),
    (DATE '2026-10-18', 'recipe_opened',   'ios',     '4.9',      0, 303),
    (DATE '2026-10-25', 'recipe_opened',   'ios',     '4.9',      0, 303),
    (DATE '2026-11-01', 'recipe_opened',   'ios',     '4.9',      0, 303),
    (DATE '2026-11-08', 'recipe_opened',   'ios',     '4.9',      0, 303),
    (DATE '2026-10-18', 'recipe_opened',   'web',     'web',      0,  62),
    (DATE '2026-10-25', 'recipe_opened',   'web',     'web',      0,  63),
    (DATE '2026-11-01', 'recipe_opened',   'web',     'web',      0,  62),
    (DATE '2026-11-08', 'recipe_opened',   'web',     'web',      0,  63),
    (DATE '2026-11-14', 'recipe_opened',   'android', '4.9',      0, 380),
    (DATE '2026-11-14', 'recipe_opened',   'ios',     '4.9',      0, 260),
    (DATE '2026-11-14', 'recipe_opened',   'web',     'web',      0,  71),
    (DATE '2026-11-15', 'app_opened',      'android', '4.9',      0, 290),
    (DATE '2026-11-15', 'login_succeeded', 'android', '4.9',      0, 267),
    (DATE '2026-11-15', 'recipe_opened',   'android', '4.9',      0, 214),
    (DATE '2026-11-15', 'app_opened',      'android', '5.0',   1000, 300),
    (DATE '2026-11-15', 'login_succeeded', 'android', '5.0',   1000, 146),
    (DATE '2026-11-15', 'recipe_opened',   'android', '5.0',   1000, 116),
    (DATE '2026-11-15', 'recipe_opened',   'ios',     '4.9',      0, 301),
    (DATE '2026-11-15', 'recipe_opened',   'web',     'web',      0,  63)
) AS d(day, event_name, platform, app_version, first_user, users)
CROSS JOIN generate_series(1, d.users) AS g(i);

-- Example: on Sunday 15, each user opens a second recipe one hour later
INSERT INTO events
SELECT user_id, event_name, event_time + INTERVAL '1 hour', platform, app_version
FROM events
WHERE event_name = 'recipe_opened'
  AND event_time >= TIMESTAMP '2026-11-15 00:00:00'
  AND event_time < TIMESTAMP '2026-11-16 00:00:00';
