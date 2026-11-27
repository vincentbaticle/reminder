-- Example: one row per shopping list created from a recipe
CREATE TABLE shopping_lists (
    user_id     text NOT NULL,
    recipe_id   text NOT NULL,
    created_at  timestamp NOT NULL
);

-- Example: one row per tap on "I cooked it"
CREATE TABLE recipe_cooked (
    user_id    text NOT NULL,
    recipe_id  text NOT NULL,
    cooked_at  timestamp NOT NULL
);
