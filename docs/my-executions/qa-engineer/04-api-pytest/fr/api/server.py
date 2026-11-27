"""my-api en version locale : juste ce qu'il faut pour que la suite de l'exercice 4 tourne."""

import json
import os
import re
import secrets
import threading
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs

EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
MAX_NAME_LENGTH = 50
CLIENT_ID = os.environ["TEST_CLIENT_ID"]
CLIENT_SECRET = os.environ["TEST_CLIENT_SECRET"]

users: dict[str, dict] = {}
tokens: set[str] = set()
lock = threading.Lock()


# Exemple : les règles de l'énoncé, e-mail au bon format et nom de 1 à 50 caractères
def is_valid(body: object) -> bool:
    if not isinstance(body, dict):
        return False
    email, name = body.get("email"), body.get("name")
    return (
        isinstance(email, str)
        and EMAIL_PATTERN.match(email) is not None
        and isinstance(name, str)
        and 1 <= len(name) <= MAX_NAME_LENGTH
    )


# Exemple : les trois routes, le jeton vérifié avant tout le reste
class Handler(BaseHTTPRequestHandler):
    def send_json(self, status: int, payload: dict) -> None:
        data = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def read_body(self) -> bytes:
        return self.rfile.read(int(self.headers.get("Content-Length") or 0))

    def authorized(self) -> bool:
        header = self.headers.get("Authorization", "")
        return header.startswith("Bearer ") and header.removeprefix("Bearer ") in tokens

    def do_GET(self) -> None:
        if self.path == "/health":
            self.send_json(200, {"status": "ok"})
        elif not self.path.startswith("/users/"):
            self.send_json(404, {"detail": "route inconnue"})
        elif not self.authorized():
            self.send_json(401, {"detail": "jeton manquant ou invalide"})
        elif (user := users.get(self.path.removeprefix("/users/"))) is None:
            self.send_json(404, {"detail": "utilisateur introuvable"})
        else:
            self.send_json(200, user)

    def do_POST(self) -> None:
        body = self.read_body()
        if self.path == "/auth/token":
            form = {key: values[0] for key, values in parse_qs(body.decode()).items()}
            if form.get("client_id") != CLIENT_ID or form.get("client_secret") != CLIENT_SECRET:
                self.send_json(401, {"detail": "client inconnu"})
                return
            token = secrets.token_hex(16)
            tokens.add(token)
            self.send_json(200, {"access_token": token, "token_type": "bearer"})
        elif self.path != "/users":
            self.send_json(404, {"detail": "route inconnue"})
        elif not self.authorized():
            self.send_json(401, {"detail": "jeton manquant ou invalide"})
        else:
            self.create_user(body)

    def create_user(self, body: bytes) -> None:
        try:
            payload = json.loads(body or b"null")
        except json.JSONDecodeError:
            payload = None
        if not is_valid(payload):
            self.send_json(422, {"detail": "corps invalide"})
            return
        with lock:
            if any(user["email"] == payload["email"] for user in users.values()):
                self.send_json(409, {"detail": "e-mail déjà pris"})
                return
            user = {"id": str(uuid.uuid4()), "email": payload["email"], "name": payload["name"]}
            users[user["id"]] = user
        self.send_json(201, user)

    def log_message(self, format: str, *args: object) -> None:
        return


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", 8000), Handler).serve_forever()
