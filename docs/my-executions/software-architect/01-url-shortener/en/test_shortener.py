import duckdb
import pytest
import shortener
from shortener import ALPHABET, CODE_LENGTH, MAX_ATTEMPTS, create_link, new_code

# Example: the links table, reduced to the columns create_link needs
SCHEMA = """
CREATE TABLE links (
    code     VARCHAR(16) PRIMARY KEY,
    long_url TEXT        NOT NULL,
    owner_id BIGINT      NOT NULL
)
"""


# Example: a small connection that accepts %s and returns rowcount, like a PostgreSQL driver
class DuckDbAdapter:
    def __init__(self) -> None:
        self.conn = duckdb.connect()
        self.conn.execute(SCHEMA)

    def execute(self, sql: str, params: tuple):
        cursor = self.conn.execute(sql.replace("%s", "?"), params)
        self.rowcount = cursor.fetchone()[0]
        return self

    def count(self) -> int:
        return self.conn.execute("SELECT count(*) FROM links").fetchone()[0]


# Good: 7 characters, all from the Base62 alphabet
def test_code_has_seven_base62_characters():
    code = new_code()
    assert len(code) == CODE_LENGTH
    assert set(code) <= set(ALPHABET)


# Good: a thousand codes drawn, no duplicate and no predictable sequence
def test_a_thousand_codes_are_all_different():
    codes = [new_code() for _ in range(1_000)]
    assert len(set(codes)) == 1_000
    assert codes != sorted(codes)


# Good: a code already taken is drawn again, the existing link stays intact
def test_collision_draws_a_new_code(monkeypatch):
    db = DuckDbAdapter()
    draws = iter(["aZ3k9Qx", "aZ3k9Qx", "b7Hq2Lm"])
    monkeypatch.setattr(shortener, "new_code", lambda: next(draws))

    assert create_link(db, "https://example.com/first", 1) == "aZ3k9Qx"
    assert create_link(db, "https://example.com/second", 2) == "b7Hq2Lm"
    assert db.count() == 2
    first = db.conn.execute("SELECT long_url FROM links WHERE code = 'aZ3k9Qx'").fetchone()[0]
    assert first == "https://example.com/first"


# Good: after MAX_ATTEMPTS collisions, a clear error rather than an endless loop
def test_gives_up_after_max_attempts(monkeypatch):
    db = DuckDbAdapter()
    create_link(db, "https://example.com/first", 1)
    taken = db.conn.execute("SELECT code FROM links").fetchone()[0]
    calls = []
    monkeypatch.setattr(shortener, "new_code", lambda: calls.append(1) or taken)

    with pytest.raises(RuntimeError):
        create_link(db, "https://example.com/second", 2)
    assert len(calls) == MAX_ATTEMPTS
    assert db.count() == 1
