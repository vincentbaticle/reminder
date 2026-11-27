-- Exemple : une MR fusionnée par ligne, exportée chaque nuit depuis la forge
CREATE TABLE merge_requests (
    team           TEXT NOT NULL,
    opened_at      TIMESTAMP NOT NULL,
    merged_at      TIMESTAMP NOT NULL,
    lines_added    INTEGER NOT NULL,
    lines_deleted  INTEGER NOT NULL
);
