import sqlite3
from typing import TypedDict


# Exemple : le type renvoyé, une ligne de la table users
class User(TypedDict):
    id: int
    email: str
    display_name: str


# Bien : type vérifié à l'exécution, requête paramétrée, None si absent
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
