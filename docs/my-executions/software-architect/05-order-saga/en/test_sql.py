from pathlib import Path

import duckdb

HERE = Path(__file__).parent
CHARGE = (
    "INSERT INTO charges VALUES (?, 'o-42', ?, 'succeeded') ON CONFLICT (idempotency_key) DO NOTHING"
)


# Example: an in-memory database with the tables of the exercise and saga o-42
def connect() -> duckdb.DuckDBPyConnection:
    conn = duckdb.connect()
    for name in ("schema.sql", "charges.sql", "data.sql"):
        conn.execute((HERE / name).read_text())
    return conn


# Example: the statements of a SQL file, one by one
def statements(name: str) -> list[str]:
    text = (HERE / name).read_text()
    return [part.strip() for part in text.split(";") if part.strip()]


# Good: the same key replayed does not create a second charge, the first answer is read back
def test_same_idempotency_key_charges_once():
    conn = connect()
    conn.execute(CHARGE, ("o-42:charge_payment", 4990))
    conn.execute(CHARGE, ("o-42:charge_payment", 9999))
    rows = conn.execute("SELECT amount_cents, status FROM charges").fetchall()
    assert rows == [(4990, "succeeded")]


# Good: the state and the event are written together
def test_outbox_commits_state_and_event_together():
    conn = connect()
    conn.execute((HERE / "outbox.sql").read_text())
    assert conn.execute("SELECT state FROM sagas WHERE order_id = 'o-42'").fetchone()[0] == "completed"
    assert conn.execute("SELECT type FROM outbox").fetchall() == [("OrderConfirmed",)]


# Good: a crash before COMMIT keeps neither the state nor the event, never one without the other
def test_crash_before_commit_keeps_neither():
    conn = connect()
    for statement in statements("outbox.sql"):
        if statement.endswith("COMMIT"):
            break
        conn.execute(statement)
    conn.execute("ROLLBACK")
    assert conn.execute("SELECT state FROM sagas WHERE order_id = 'o-42'").fetchone()[0] == "paid"
    assert conn.execute("SELECT count(*) FROM outbox").fetchone()[0] == 0
