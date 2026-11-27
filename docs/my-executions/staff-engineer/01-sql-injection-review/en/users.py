import sqlite3
from typing import TypedDict


# Example: the returned type, one row of the users table
class User(TypedDict):
    id: int
    email: str
    display_name: str


# Good: type checked at runtime, parameterized query, None when absent
def get_user(db: sqlite3.Connection, user_id: int) -> User | None:
    if not isinstance(user_id, int):
        raise TypeError("User ID must be an int.")
    if user_id <= 0:
        raise ValueError("User ID must be positive.")

    row = db.execute(
        "SELECT id, email, display_name FROM users WHERE id = :id",
        {"id": user_id},
    ).fetchone()

    if row is None:
        return None
    return User(id=row[0], email=row[1], display_name=row[2])
