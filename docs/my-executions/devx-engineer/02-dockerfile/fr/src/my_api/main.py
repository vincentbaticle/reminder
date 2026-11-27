"""Smallest ASGI app of my-api, enough to check that the image serves requests."""

import json


# Exemple : une route /health qui répond 200, tout le reste répond 404
async def app(scope, receive, send):
    """Answer GET /health with a JSON status."""
    if scope["type"] != "http":
        return
    found = scope["path"] == "/health"
    body = json.dumps({"status": "ok"} if found else {"error": "not found"}).encode()
    await send({
        "type": "http.response.start",
        "status": 200 if found else 404,
        "headers": [(b"content-type", b"application/json")],
    })
    await send({"type": "http.response.body", "body": body})
