-- Exemple : une ligne par liste de courses créée depuis une recette
CREATE TABLE shopping_lists (
    user_id     text NOT NULL,
    recipe_id   text NOT NULL,
    created_at  timestamp NOT NULL
);

-- Exemple : une ligne par appui sur « j'ai cuisiné »
CREATE TABLE recipe_cooked (
    user_id    text NOT NULL,
    recipe_id  text NOT NULL,
    cooked_at  timestamp NOT NULL
);
