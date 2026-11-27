-- Bien : une ligne par utilisateur et par recette, à la première liste créée
WITH lists AS (
    SELECT user_id, recipe_id, MIN(created_at) AS list_at
    FROM shopping_lists
    WHERE created_at >= DATE '2026-11-02'
      AND created_at < DATE '2026-11-30'
    GROUP BY user_id, recipe_id
),
-- Bien : la recette de la liste est cuisinée dans les 7 jours qui suivent
cooked AS (
    SELECT DISTINCT l.user_id
    FROM lists AS l
    JOIN recipe_cooked AS c
      ON c.user_id = l.user_id
     AND c.recipe_id = l.recipe_id
     AND c.cooked_at BETWEEN l.list_at AND l.list_at + INTERVAL '7 days'
)
-- Bien : un taux, avec son dénominateur visible
SELECT
    COUNT(DISTINCT l.user_id) AS users_with_list,
    COUNT(DISTINCT c.user_id) AS users_who_cooked,
    ROUND(100.0 * COUNT(DISTINCT c.user_id) / COUNT(DISTINCT l.user_id), 1) AS list_to_cook_pct
FROM lists AS l
LEFT JOIN cooked AS c ON c.user_id = l.user_id;
