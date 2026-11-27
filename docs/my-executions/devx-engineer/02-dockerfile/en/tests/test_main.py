"""Tests of my-api, run in the dev image with the code mounted as a volume."""

import asyncio

from my_api.main import app


# Example: calls the ASGI app without a server and keeps the sent messages
def call(path: str) -> list[dict]:
    """Return the ASGI messages the app sends for a GET request."""
    messages = []

    async def receive():
        """Return an empty request body."""
        return {"type": "http.request", "body": b""}

    async def send(message):
        """Keep each message."""
        messages.append(message)

    asyncio.run(app({"type": "http", "path": path, "method": "GET"}, receive, send))
    return messages


# Good: the health route answers 200, the dev target does have pytest
def test_health_answers_200():
    """GET /health returns 200 and status ok."""
    start, body = call("/health")

    assert start["status"] == 200
    assert body["body"] == b'{"status": "ok"}'


# Good: an unknown route answers 404
def test_unknown_route_answers_404():
    """Any other path returns 404."""
    assert call("/nope")[0]["status"] == 404
