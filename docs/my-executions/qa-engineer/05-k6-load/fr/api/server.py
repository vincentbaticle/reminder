"""API de catalogue en version locale, cible du test de charge de l'exercice 5."""

import json
import os
import re
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOKEN = os.environ["TEST_TOKEN"]
CART_DELAY_SECONDS = int(os.environ.get("CART_DELAY_MS", "0")) / 1000
PRODUCT_COUNT = 5000
PAGE_SIZE = 20
PRODUCT_PATH = re.compile(r"^/products/(\d+)$")


# Exemple : un produit inventé, calculé à partir de son identifiant
def product(product_id: int) -> dict:
    return {"id": product_id, "name": f"Produit {product_id}", "price_cents": 500 + product_id % 50 * 100}


# Exemple : les trois routes de l'énoncé, protégées par le jeton, avec un délai réglable sur l'ajout au panier
class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def send_json(self, status: int, payload: object) -> None:
        data = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def authorized(self) -> bool:
        return self.headers.get("Authorization") == f"Bearer {TOKEN}"

    def do_GET(self) -> None:
        if self.path == "/health":
            self.send_json(200, {"status": "ok"})
        elif not self.authorized():
            self.send_json(401, {"detail": "jeton manquant ou invalide"})
        elif self.path.startswith("/products?"):
            self.send_json(200, [product(i) for i in range(1, PAGE_SIZE + 1)])
        elif (match := PRODUCT_PATH.match(self.path)) and 1 <= int(match.group(1)) <= PRODUCT_COUNT:
            self.send_json(200, product(int(match.group(1))))
        else:
            self.send_json(404, {"detail": "introuvable"})

    def do_POST(self) -> None:
        body = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
        if self.path != "/cart/items":
            self.send_json(404, {"detail": "introuvable"})
        elif not self.authorized():
            self.send_json(401, {"detail": "jeton manquant ou invalide"})
        else:
            time.sleep(CART_DELAY_SECONDS)
            self.send_json(201, {"product_id": body.get("product_id"), "quantity": body.get("quantity")})

    def log_message(self, format: str, *args: object) -> None:
        return


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", 8000), Handler).serve_forever()
