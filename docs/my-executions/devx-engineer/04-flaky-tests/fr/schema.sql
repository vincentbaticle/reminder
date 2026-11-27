-- Exemple : une ligne par test et par pipeline, écrite par le collecteur
CREATE TABLE test_runs (
    test_name    TEXT NOT NULL,
    owner_team   TEXT NOT NULL,
    commit_sha   TEXT NOT NULL,
    pipeline_id  BIGINT NOT NULL,
    status       TEXT NOT NULL,
    duration_s   DOUBLE PRECISION NOT NULL,
    run_at       TIMESTAMPTZ NOT NULL
);
