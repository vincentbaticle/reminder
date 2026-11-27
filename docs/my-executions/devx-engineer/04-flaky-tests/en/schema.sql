-- Example: one row per test and per pipeline, written by the collector
CREATE TABLE test_runs (
    test_name    TEXT NOT NULL,
    owner_team   TEXT NOT NULL,
    commit_sha   TEXT NOT NULL,
    pipeline_id  BIGINT NOT NULL,
    status       TEXT NOT NULL,
    duration_s   DOUBLE PRECISION NOT NULL,
    run_at       TIMESTAMPTZ NOT NULL
);
