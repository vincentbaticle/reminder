"""Tests for the SCIM client, against a small local SCIM server started by the test."""

import json
import threading
import time
from collections.abc import Iterator
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest
import requests
from scim_client import PATCH_SCHEMA, HttpScimClient

GRACE = {"id": "u1", "externalId": "hris-10051", "userName": "grace@acme.example", "active": True}


# Example: a fake identity provider that keeps every request it receives
class FakeScimHandler(BaseHTTPRequestHandler):
    """Answer like a SCIM server and record each request in the server object."""

    def _record(self) -> dict:
        length = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(length) if length else b""
        request = {
            "method": self.command,
            "path": self.path,
            "headers": dict(self.headers),
            "body": json.loads(body) if body else None,
        }
        self.server.requests.append(request)
        return request

    def _reply(self, status: int, payload: dict | None = None) -> None:
        self.send_response(status)
        self.send_header("Content-Type", "application/scim+json")
        data = json.dumps(payload or {}).encode()
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self) -> None:  # noqa: N802, name required by http.server
        self._record()
        if self.server.mode == "slow":
            time.sleep(1)
        if self.server.mode == "error":
            self._reply(500, {"detail": "provider outage"})
        elif "hris-10051" in requests.utils.unquote(self.path):
            self._reply(200, {"totalResults": 1, "Resources": [GRACE]})
        else:
            self._reply(200, {"totalResults": 0, "Resources": []})

    def do_POST(self) -> None:  # noqa: N802
        request = self._record()
        self._reply(201, {**request["body"], "id": "u2"})

    def do_PATCH(self) -> None:  # noqa: N802
        self._record()
        self._reply(204 if self.server.mode != "error" else 500)

    def log_message(self, *args: object) -> None:
        """Keep the test output quiet."""


@pytest.fixture
def server() -> Iterator[ThreadingHTTPServer]:
    """Start the fake SCIM server on a free local port, stop it after the test."""
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), FakeScimHandler)
    httpd.requests, httpd.mode = [], "ok"
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    yield httpd
    httpd.shutdown()
    httpd.server_close()


def client_for(httpd: ThreadingHTTPServer, timeout: float = 5.0) -> HttpScimClient:
    """Build the real client pointed at the fake server."""
    return HttpScimClient(f"http://127.0.0.1:{httpd.server_port}/scim/v2/", "test-token", timeout)


# Good: the lookup goes through externalId, the stable HRIS id
def test_find_uses_the_hris_id_filter(server: ThreadingHTTPServer) -> None:
    assert client_for(server).find_by_external_id("hris-10051") == GRACE
    sent = server.requests[0]
    assert requests.utils.unquote(sent["path"]).endswith('filter=externalId+eq+"hris-10051"')
    assert sent["headers"]["Authorization"] == "Bearer test-token"


# Good: no account found gives None, not an error
def test_find_returns_none_when_unknown(server: ThreadingHTTPServer) -> None:
    assert client_for(server).find_by_external_id("hris-99999") is None


# Good: deactivating sends a SCIM PATCH on active, never a DELETE
def test_set_active_sends_a_patch_not_a_delete(server: ThreadingHTTPServer) -> None:
    client_for(server).set_active("u1", False)
    sent = server.requests[0]
    assert (sent["method"], sent["path"]) == ("PATCH", "/scim/v2/Users/u1")
    assert sent["headers"]["Content-Type"] == "application/scim+json"
    assert sent["body"] == {
        "schemas": [PATCH_SCHEMA],
        "Operations": [{"op": "replace", "path": "active", "value": False}],
    }


# Good: a server error raises, so the HRIS gets a 500 and resends
def test_server_error_raises(server: ThreadingHTTPServer) -> None:
    server.mode = "error"
    with pytest.raises(requests.HTTPError):
        client_for(server).find_by_external_id("hris-10051")


# Good: a server that does not answer fails the call after the timeout, instead of hanging
def test_slow_server_hits_the_timeout(server: ThreadingHTTPServer) -> None:
    server.mode = "slow"
    with pytest.raises(requests.Timeout):
        client_for(server, timeout=0.2).find_by_external_id("hris-10051")
