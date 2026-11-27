import os
import threading
import time
from pathlib import Path

import psycopg
import pytest

HERE = Path(__file__).parent
URL = os.environ["DATABASE_URL"]
INSERT = "INSERT INTO bookings (id, provider_id, during, status) VALUES (%s, %s, %s, %s)"


# Example: a fresh bookings table for each test, created by the exercise file
@pytest.fixture
def conn():
    with psycopg.connect(URL, autocommit=True) as conn:
        conn.execute("DROP TABLE IF EXISTS bookings, naive_bookings")
        conn.execute((HERE / "bookings.sql").read_text())
        conn.execute(INSERT, (1, 7, "[2026-12-01 10:00+00, 2026-12-01 11:00+00)", "confirmed"))
        yield conn


# Good: a slot that overlaps an active booking of the same provider is rejected
def test_overlapping_booking_is_rejected(conn):
    with pytest.raises(psycopg.errors.ExclusionViolation):
        conn.execute(INSERT, (2, 7, "[2026-12-01 10:30+00, 2026-12-01 11:30+00)", "pending"))


# Good: the same slot with another provider is accepted
def test_same_slot_with_another_provider_is_accepted(conn):
    conn.execute(INSERT, (2, 8, "[2026-12-01 10:00+00, 2026-12-01 11:00+00)", "pending"))


# Good: two back-to-back slots do not overlap, the end bound is excluded
def test_back_to_back_slots_are_accepted(conn):
    conn.execute(INSERT, (2, 7, "[2026-12-01 11:00+00, 2026-12-01 12:00+00)", "pending"))


# Good: a cancelled booking frees the slot
def test_cancelled_booking_frees_the_slot(conn):
    conn.execute("UPDATE bookings SET status = 'cancelled' WHERE id = 1")
    conn.execute(INSERT, (2, 7, "[2026-12-01 10:00+00, 2026-12-01 11:00+00)", "pending"))


# Good: two instances writing at the same time, the second waits for the first then is rejected
def test_concurrent_writers_cannot_both_book(conn):
    slot = "[2026-12-02 09:00+00, 2026-12-02 10:00+00)"
    errors = []
    with psycopg.connect(URL) as first, psycopg.connect(URL) as second:
        first.execute(INSERT, (10, 7, slot, "pending"))

        def second_writer():
            try:
                second.execute(INSERT, (11, 7, slot, "pending"))
                second.commit()
            except psycopg.errors.ExclusionViolation as error:
                errors.append(error)

        thread = threading.Thread(target=second_writer)
        thread.start()
        time.sleep(0.3)
        assert thread.is_alive()
        first.commit()
        thread.join(timeout=5)
    assert len(errors) == 1
    assert conn.execute("SELECT count(*) FROM bookings WHERE during && %s", (slot,)).fetchone()[0] == 1


# Avoid: check then insert without a constraint, two instances get the same slot
def test_check_then_insert_without_constraint_double_books(conn):
    conn.execute("CREATE TABLE naive_bookings (id BIGINT PRIMARY KEY, provider_id BIGINT, during TSTZRANGE)")
    slot = "[2026-12-03 09:00+00, 2026-12-03 10:00+00)"
    overlap = "SELECT count(*) FROM naive_bookings WHERE provider_id = 7 AND during && %s"
    insert = "INSERT INTO naive_bookings VALUES (%s, 7, %s)"
    with psycopg.connect(URL) as first, psycopg.connect(URL) as second:
        assert first.execute(overlap, (slot,)).fetchone()[0] == 0
        assert second.execute(overlap, (slot,)).fetchone()[0] == 0
        first.execute(insert, (1, slot))
        second.execute(insert, (2, slot))
        first.commit()
        second.commit()
    assert conn.execute("SELECT count(*) FROM naive_bookings").fetchone()[0] == 2
