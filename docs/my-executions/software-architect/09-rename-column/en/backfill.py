import time

BATCH_SIZE = 5_000
PAUSE_SECONDS = 0.2

# Good: one batch per id range, skipping rows already copied
BACKFILL_BATCH = """
    UPDATE users
    SET email = mail
    WHERE id > %s AND id <= %s
      AND email IS DISTINCT FROM mail
"""


# Good: short batches with a pause, resumable
def backfill_email(conn) -> None:
    max_id = conn.execute("SELECT max(id) FROM users").fetchone()[0] or 0
    last_id = 0
    while last_id < max_id:
        upper = last_id + BATCH_SIZE
        with conn.transaction():
            conn.execute(BACKFILL_BATCH, (last_id, upper))
        last_id = upper
        time.sleep(PAUSE_SECONDS)
