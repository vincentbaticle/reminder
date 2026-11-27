import duckdb
import pytest
import shortener
from shortener import ALPHABET, CODE_LENGTH, MAX_ATTEMPTS, create_link, new_code

# Exemple : la table des liens, réduite aux colonnes dont create_link a besoin
SCHEMA = """
CREATE TABLE links (
    code     VARCHAR(16) PRIMARY KEY,
    long_url TEXT        NOT NULL,
    owner_id BIGINT      NOT NULL
)
"""


# Exemple : une petite connexion qui accepte les %s et renvoie rowcount, comme un pilote PostgreSQL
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


# Bien : 7 caractères, tous pris dans l'alphabet Base62
def test_code_has_seven_base62_characters():
    code = new_code()
    assert len(code) == CODE_LENGTH
    assert set(code) <= set(ALPHABET)


# Bien : mille codes tirés, aucun doublon ni suite prévisible
def test_a_thousand_codes_are_all_different():
    codes = [new_code() for _ in range(1_000)]
    assert len(set(codes)) == 1_000
    assert codes != sorted(codes)


# Bien : un code déjà pris est retiré, le lien existant reste intact
def test_collision_draws_a_new_code(monkeypatch):
    db = DuckDbAdapter()
    draws = iter(["aZ3k9Qx", "aZ3k9Qx", "b7Hq2Lm"])
    monkeypatch.setattr(shortener, "new_code", lambda: next(draws))

    assert create_link(db, "https://example.com/first", 1) == "aZ3k9Qx"
    assert create_link(db, "https://example.com/second", 2) == "b7Hq2Lm"
    assert db.count() == 2
    first = db.conn.execute("SELECT long_url FROM links WHERE code = 'aZ3k9Qx'").fetchone()[0]
    assert first == "https://example.com/first"


# Bien : après MAX_ATTEMPTS collisions, une erreur claire plutôt qu'une boucle sans fin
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
