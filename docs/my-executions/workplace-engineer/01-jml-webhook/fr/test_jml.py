"""Tests for the HRIS lifecycle job, with an in-memory SCIM fake."""

import hashlib
import hmac
import json
from datetime import UTC, datetime

from event_store import SqliteEventStore
from jml import handle_event

SECRET = b"test-secret"
NOW = datetime(2026, 11, 30, 18, 5, tzinfo=UTC)


# Exemple : un faux client SCIM en mémoire, aucun appel réseau
class FakeScim:
    """In-memory stand-in for the identity provider's SCIM API."""

    def __init__(self) -> None:
        self.users: dict[str, dict] = {}

    def find_by_external_id(self, external_id: str) -> dict | None:
        """Return the stored user with this externalId, if any."""
        return next(
            (u for u in self.users.values() if u["externalId"] == external_id), None
        )

    def create_user(self, payload: dict) -> dict:
        """Store a user and give it an id."""
        user = {**payload, "id": f"u{len(self.users) + 1}"}
        self.users[user["id"]] = user
        return user

    def set_active(self, user_id: str, active: bool) -> None:
        """Flip the active flag of a stored user."""
        self.users[user_id]["active"] = active


def signed(event: dict) -> tuple[bytes, str]:
    """Serialize an event and sign it like the HRIS does."""
    body = json.dumps(event).encode()
    digest = hmac.new(SECRET, body, hashlib.sha256).hexdigest()
    return body, f"sha256={digest}"


def event(kind: str, effective_at: str, event_id: str = "evt-1") -> dict:
    """Build a test event for grace."""
    return {
        "event_id": event_id,
        "type": kind,
        "employee_id": "hris-10051",
        "email": "grace@acme.example",
        "team": "team-core",
        "effective_at": effective_at,
    }


# Bien : le même événement reçu deux fois ne crée qu'un compte
def test_same_joiner_twice_creates_one_account() -> None:
    scim, store = FakeScim(), SqliteEventStore()
    body, sig = signed(event("joiner", "2026-12-01T09:00:00+00:00"))
    assert handle_event(body, sig, SECRET, scim, store, NOW) == "applied"
    assert handle_event(body, sig, SECRET, scim, store, NOW) == "duplicate"
    assert len(scim.users) == 1


# Bien : un départ daté du futur ne coupe rien aujourd'hui
def test_future_leaver_is_deferred() -> None:
    scim = FakeScim()
    scim.create_user({"externalId": "hris-10051", "active": True})
    body, sig = signed(event("leaver", "2026-12-15T18:00:00+00:00"))
    assert handle_event(body, sig, SECRET, scim, SqliteEventStore(), NOW) == "deferred"
    assert scim.users["u1"]["active"] is True


# Bien : une signature fausse ne touche à rien
def test_bad_signature_changes_nothing() -> None:
    scim = FakeScim()
    body, _ = signed(event("joiner", "2026-12-01T09:00:00+00:00"))
    assert handle_event(body, "sha256=forged", SECRET, scim, SqliteEventStore(), NOW) == "rejected"
    assert scim.users == {}


# Bien : la simulation ne modifie rien et ne marque pas l'événement comme appliqué
def test_dry_run_changes_nothing() -> None:
    scim, store = FakeScim(), SqliteEventStore()
    body, sig = signed(event("joiner", "2026-12-01T09:00:00+00:00"))
    handle_event(body, sig, SECRET, scim, store, NOW, dry_run=True)
    assert scim.users == {} and store.status("evt-1") is None
