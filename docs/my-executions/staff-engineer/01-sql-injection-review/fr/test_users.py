import sqlite3

import pytest
from users import get_user


# Exemple : une base en mémoire, avec une colonne sensible que get_user ne doit pas renvoyer
@pytest.fixture
def db():
    connection = sqlite3.connect(":memory:")
    connection.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, email TEXT, display_name TEXT, password_hash TEXT)")
    connection.execute("INSERT INTO users VALUES (1, 'ada@example.com', 'Ada', 'hash-of-ada')")
    yield connection
    connection.close()


# Bien : un utilisateur existant donne les trois champs du contrat, jamais password_hash
def test_returns_only_contract_fields(db):
    assert get_user(db, 1) == {"id": 1, "email": "ada@example.com", "display_name": "Ada"}


# Bien : un utilisateur absent donne None
def test_returns_none_when_user_does_not_exist(db):
    assert get_user(db, 999999) is None


# Bien : un identifiant nul ou négatif est refusé
def test_rejects_non_positive_id(db):
    with pytest.raises(ValueError):
        get_user(db, 0)


# Bien : une chaîne hostile est refusée avant la requête
def test_rejects_hostile_string_id(db):
    with pytest.raises(TypeError):
        get_user(db, "1 OR 1=1")


# Bien : une erreur de base remonte en exception
def test_propagates_database_error(db):
    db.execute("DROP TABLE users")
    with pytest.raises(sqlite3.OperationalError):
        get_user(db, 1)
