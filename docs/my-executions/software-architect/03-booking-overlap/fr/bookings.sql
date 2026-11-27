-- Bien : btree_gist permet de combiner = et && dans une contrainte
CREATE EXTENSION IF NOT EXISTS btree_gist;

-- Bien : la base refuse deux réservations actives qui se chevauchent
CREATE TABLE bookings (
    id          BIGINT PRIMARY KEY,
    provider_id BIGINT    NOT NULL,
    during      TSTZRANGE NOT NULL,
    status      TEXT      NOT NULL,
    EXCLUDE USING gist (provider_id WITH =, during WITH &&) WHERE (status <> 'cancelled')
);
