-- Exemple : colonnes typées pour les champs communs, JSONB pour le reste
CREATE TABLE products (
    id          BIGINT PRIMARY KEY,
    name        TEXT          NOT NULL,
    category    TEXT          NOT NULL,
    price_cents INTEGER       NOT NULL CHECK (price_cents >= 0),
    attributes  JSONB         NOT NULL DEFAULT '{}'::jsonb,
    CHECK (jsonb_typeof(attributes) = 'object')
);
-- Exemple : un index GIN qui sert l'opérateur @>
CREATE INDEX products_attributes_gin ON products USING GIN (attributes jsonb_path_ops);
