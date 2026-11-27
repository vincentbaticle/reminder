-- Example: the state of each saga (no primary key here: DuckDB refuses to update a list column of an indexed row inside a transaction)
CREATE TABLE sagas (
    order_id TEXT   NOT NULL,
    state    TEXT   NOT NULL,
    done     TEXT[] NOT NULL
);
-- Example: the events to publish, read by the relay
CREATE TABLE outbox (
    event_id UUID PRIMARY KEY,
    type     TEXT NOT NULL,
    payload  TEXT NOT NULL
);
