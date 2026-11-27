import os
from pathlib import Path

import backfill
import psycopg
import pytest

HERE = Path(__file__).parent
V1_INSERT = "INSERT INTO users (id, mail) VALUES (%s, %s)"
V2_INSERT = "INSERT INTO users (id, mail, email) VALUES (%s, %s, %s)"


# Example: a fresh users table for each test, in autocommit so that CONCURRENTLY is allowed
@pytest.fixture
def conn():
    with psycopg.connect(os.environ["DATABASE_URL"], autocommit=True) as conn:
        conn.execute("DROP TABLE IF EXISTS users")
        run_file(conn, "data.sql")
        yield conn


# Example: run a migration file statement by statement, like a migration tool
def run_file(conn, name: str) -> None:
    for statement in (HERE / name).read_text().split(";"):
        if statement.strip():
            conn.execute(statement)


# Example: the number of rows that still differ, read by the check query
def remaining(conn) -> int:
    return conn.execute((HERE / "check_backfill.sql").read_text()).fetchone()[0]


# Example: the backfill with batches of 5 and no pause, to see several batches on twelve rows
@pytest.fixture
def small_batches(monkeypatch):
    pauses = []
    monkeypatch.setattr(backfill, "BATCH_SIZE", 5)
    monkeypatch.setattr(backfill.time, "sleep", pauses.append)
    return pauses


# Avoid: the direct rename breaks the v1 instances that still read mail
def test_direct_rename_breaks_v1(conn):
    conn.execute("ALTER TABLE users RENAME COLUMN mail TO email")
    with pytest.raises(psycopg.errors.UndefinedColumn):
        conn.execute("SELECT id, mail FROM users")


# Good: after the expand, v1 reads and writes as before
def test_expand_keeps_v1_working(conn):
    run_file(conn, "01_expand.sql")
    conn.execute(V1_INSERT, (20, "hedy@example.com"))
    assert conn.execute("SELECT count(mail), count(email) FROM users").fetchone() == (13, 0)


# Good: the backfill copies every row in batches and the check drops to 0
def test_backfill_copies_every_row_in_batches(conn, small_batches):
    run_file(conn, "01_expand.sql")
    conn.execute(V2_INSERT, (20, "hedy@example.com", "hedy@example.com"))
    assert remaining(conn) == 12

    backfill.backfill_email(conn)

    assert remaining(conn) == 0
    assert len(small_batches) == 4


# Good: running the backfill again rewrites no row already copied
def test_backfill_is_resumable(conn, small_batches):
    run_file(conn, "01_expand.sql")
    backfill.backfill_email(conn)
    versions = conn.execute("SELECT id, xmin::text FROM users ORDER BY id").fetchall()

    backfill.backfill_email(conn)

    assert conn.execute("SELECT id, xmin::text FROM users ORDER BY id").fetchall() == versions


# Avoid: a v1 instance still running after the backfill writes mail without email
def test_v1_writing_after_backfill_leaves_a_gap(conn, small_batches):
    run_file(conn, "01_expand.sql")
    backfill.backfill_email(conn)
    conn.execute(V1_INSERT, (20, "hedy@example.com"))
    assert remaining(conn) == 1


# Good: the constraints only pass if the backfill is complete
def test_constraints_refuse_an_incomplete_backfill(conn):
    run_file(conn, "01_expand.sql")
    with pytest.raises(psycopg.errors.CheckViolation):
        run_file(conn, "04_constraints.sql")


# Good: once the constraints are in place, email is required and unique
def test_constraints_make_email_required_and_unique(conn, small_batches):
    run_file(conn, "01_expand.sql")
    backfill.backfill_email(conn)
    run_file(conn, "04_constraints.sql")

    with pytest.raises(psycopg.errors.NotNullViolation):
        conn.execute(V1_INSERT, (20, "hedy@example.com"))
    with pytest.raises(psycopg.errors.UniqueViolation):
        conn.execute(V2_INSERT, (21, "ada@example.com", "ada@example.com"))


# Good: after the contract, v4 reads email and the old column is gone
def test_contract_removes_the_old_column(conn, small_batches):
    run_file(conn, "01_expand.sql")
    backfill.backfill_email(conn)
    run_file(conn, "04_constraints.sql")
    run_file(conn, "07_contract.sql")

    assert conn.execute("SELECT email FROM users WHERE id = 1").fetchone()[0] == "ada@example.com"
    with pytest.raises(psycopg.errors.UndefinedColumn):
        conn.execute("SELECT mail FROM users")
