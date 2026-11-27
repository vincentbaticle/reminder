-- Bien : utilisateurs distincts par jour et par plateforme, sur 29 jours
WITH daily AS (
    SELECT
        CAST(event_time AS DATE) AS day,
        platform,
        COUNT(DISTINCT user_id) AS active_users
    FROM events
    WHERE event_name = 'recipe_opened'
      AND event_time >= CURRENT_DATE - INTERVAL '29 days'
      AND event_time < CURRENT_DATE
    GROUP BY 1, 2
)
-- Bien : hier comparé aux quatre mêmes jours de semaine précédents
SELECT
    today.platform,
    today.active_users,
    ROUND(AVG(past.active_users)) AS same_weekday_avg,
    ROUND(
        100.0 * (today.active_users - AVG(past.active_users)) / AVG(past.active_users),
        1
    ) AS change_pct
FROM daily AS today
JOIN daily AS past
  ON past.platform = today.platform
 AND past.day IN (today.day - 7, today.day - 14, today.day - 21, today.day - 28)
WHERE today.day = CURRENT_DATE - 1
GROUP BY today.platform, today.active_users
ORDER BY change_pct;
