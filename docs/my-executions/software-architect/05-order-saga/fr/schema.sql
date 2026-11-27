-- Exemple : l'état de chaque saga (sans clé primaire ici : DuckDB refuse de mettre à jour une colonne liste d'une ligne indexée dans une transaction)
CREATE TABLE sagas (
    order_id TEXT   NOT NULL,
    state    TEXT   NOT NULL,
    done     TEXT[] NOT NULL
);
-- Exemple : les événements à publier, lus par le relais
CREATE TABLE outbox (
    event_id UUID PRIMARY KEY,
    type     TEXT NOT NULL,
    payload  TEXT NOT NULL
);
