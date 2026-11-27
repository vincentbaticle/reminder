-- Good: btree_gist allows combining = and && in one constraint
CREATE EXTENSION IF NOT EXISTS btree_gist;

-- Good: the database rejects two active overlapping bookings
CREATE TABLE bookings (
    id          BIGINT PRIMARY KEY,
    provider_id BIGINT    NOT NULL,
    during      TSTZRANGE NOT NULL,
    status      TEXT      NOT NULL,
    EXCLUDE USING gist (provider_id WITH =, during WITH &&) WHERE (status <> 'cancelled')
);
