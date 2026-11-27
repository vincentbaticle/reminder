-- Example: one deployment per row, linked to the deployed commit
CREATE TABLE deployments (
    id            BIGINT PRIMARY KEY,
    service       TEXT NOT NULL,
    environment   TEXT NOT NULL,
    commit_sha    TEXT NOT NULL,
    deployed_at   TIMESTAMPTZ NOT NULL,
    status        TEXT NOT NULL
);

-- Example: the time of each commit, to compute the lead time
CREATE TABLE commits (
    sha           TEXT PRIMARY KEY,
    service       TEXT NOT NULL,
    committed_at  TIMESTAMPTZ NOT NULL
);

-- Example: an incident, linked when possible to the deployment at fault
CREATE TABLE incidents (
    id             BIGINT PRIMARY KEY,
    service        TEXT NOT NULL,
    deployment_id  BIGINT REFERENCES deployments (id),
    started_at     TIMESTAMPTZ NOT NULL,
    resolved_at    TIMESTAMPTZ
);
