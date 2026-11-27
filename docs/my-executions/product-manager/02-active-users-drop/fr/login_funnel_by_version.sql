-- Bien : l'entonnoir de connexion par version, sur Android, depuis la sortie de la 5.0
SELECT
    app_version,
    COUNT(DISTINCT user_id) FILTER (WHERE event_name = 'app_opened') AS opened,
    COUNT(DISTINCT user_id) FILTER (WHERE event_name = 'login_succeeded') AS logged_in,
    ROUND(
        100.0 * COUNT(DISTINCT user_id) FILTER (WHERE event_name = 'login_succeeded')
        / NULLIF(COUNT(DISTINCT user_id) FILTER (WHERE event_name = 'app_opened'), 0),
        1
    ) AS login_rate_pct
FROM events
WHERE platform = 'android'
  AND event_time >= DATE '2026-11-12'
GROUP BY app_version
ORDER BY app_version;
