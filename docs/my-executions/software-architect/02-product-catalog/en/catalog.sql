-- Example: typed columns for common fields, JSONB for the rest
CREATE TABLE products (
    id          BIGINT PRIMARY KEY,
    name        TEXT          NOT NULL,
    category    TEXT          NOT NULL,
    price_cents INTEGER       NOT NULL CHECK (price_cents >= 0),
    attributes  JSONB         NOT NULL DEFAULT '{}'::jsonb,
    CHECK (jsonb_typeof(attributes) = 'object')
);
-- Example: a GIN index that serves the @> operator
CREATE INDEX products_attributes_gin ON products USING GIN (attributes jsonb_path_ops);
