import secrets

ALPHABET = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
CODE_LENGTH = 7
MAX_ATTEMPTS = 5


# Bien : 7 caractères tirés au hasard, non devinables
def new_code() -> str:
    return "".join(secrets.choice(ALPHABET) for _ in range(CODE_LENGTH))


# Bien : insérer, et retirer un code seulement en cas de collision
def create_link(db, long_url: str, owner_id: int) -> str:
    for _ in range(MAX_ATTEMPTS):
        code = new_code()
        inserted = db.execute(
            "INSERT INTO links (code, long_url, owner_id) VALUES (%s, %s, %s) "
            "ON CONFLICT (code) DO NOTHING",
            (code, long_url, owner_id),
        ).rowcount
        if inserted == 1:
            return code
    raise RuntimeError("could not allocate a unique code")
