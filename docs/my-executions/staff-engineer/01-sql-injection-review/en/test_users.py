import sqlite3

import pytest
from users import get_user


# Example: an in-memory database, with a sensitive column get_user must not return
@pytest.fixture
def db():
    connection = sqlite3.connect(":memory:")
    connection.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, email TEXT, display_name TEXT, password_hash TEXT)")
    connection.execute("INSERT INTO users VALUES (1, 'ada@example.com', 'Ada', 'hash-of-ada')")
    yield connection
    connection.close()


# Good: an existing user gives the three fields of the contract, never password_hash
def test_returns_only_contract_fields(db):
    assert get_user(db, 1) == {"id": 1, "email": "ada@example.com", "display_name": "Ada"}


# Good: a missing user gives None
def test_returns_none_when_user_does_not_exist(db):
    assert get_user(db, 999999) is None


# Good: a zero or negative identifier is refused
def test_rejects_non_positive_id(db):
    with pytest.raises(ValueError):
        get_user(db, 0)


# Good: a hostile string is refused before the query
def test_rejects_hostile_string_id(db):
    with pytest.raises(TypeError):
        get_user(db, "1 OR 1=1")


# Good: a database error is raised as an exception
def test_propagates_database_error(db):
    db.execute("DROP TABLE users")
    with pytest.raises(sqlite3.OperationalError):
        get_user(db, 1)
