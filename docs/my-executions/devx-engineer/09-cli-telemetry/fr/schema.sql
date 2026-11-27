-- Exemple : un événement par commande lancée, tel que l'API de télémétrie le range
CREATE TABLE cli_events (
    command      TEXT NOT NULL,
    exit_code    INTEGER NOT NULL,
    duration_ms  INTEGER NOT NULL,
    cli_version  TEXT NOT NULL,
    os           TEXT NOT NULL,
    team         TEXT NOT NULL,
    received_at  TIMESTAMPTZ NOT NULL
);
