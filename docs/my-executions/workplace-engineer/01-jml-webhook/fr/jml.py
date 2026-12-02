"""Apply HRIS joiner and leaver events to the identity provider through SCIM."""

import hashlib
import hmac
import json
import logging
import re
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Protocol

log = logging.getLogger("jml")

SUPPORTED_TYPES = ("joiner", "leaver")
EMPLOYEE_ID = re.compile(r"^hris-\d{1,10}$")
ACTIVATION_LEAD = timedelta(hours=15)
ENTERPRISE_SCHEMA = "urn:ietf:params:scim:schemas:extension:enterprise:2.0:User"


# Bien : un événement validé et typé avant toute action
@dataclass(frozen=True)
class HrisEvent:
    """One lifecycle event sent by the HRIS."""

    event_id: str
    type: str
    employee_id: str
    email: str
    team: str
    effective_at: datetime

    @classmethod
    def parse(cls, body: bytes) -> "HrisEvent":
        """Build an event from the raw webhook body, or raise ValueError."""
        data = json.loads(body)
        if data.get("type") not in SUPPORTED_TYPES:
            raise ValueError(f"type inconnu : {data.get('type')!r}")
        if not EMPLOYEE_ID.match(data.get("employee_id", "")):
            raise ValueError("employee_id invalide")
        return cls(
            event_id=data["event_id"],
            type=data["type"],
            employee_id=data["employee_id"],
            email=data["email"].strip().lower(),
            team=data["team"],
            effective_at=datetime.fromisoformat(data["effective_at"]),
        )


# Bien : la signature est vérifiée sur le corps brut, en temps constant
def verify_signature(body: bytes, header: str, secret: bytes) -> bool:
    """Check the HMAC-SHA256 signature the HRIS puts in a header."""
    expected = hmac.new(secret, body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(header, f"sha256={expected}")


# Exemple : ce que le traitement attend d'un client SCIM, remplaçable dans les tests
class ScimClient(Protocol):
    """Minimal SCIM operations used by the lifecycle job."""

    def find_by_external_id(self, external_id: str) -> dict | None: ...

    def create_user(self, payload: dict) -> dict: ...

    def set_active(self, user_id: str, active: bool) -> None: ...


# Exemple : ce que le traitement attend du registre des événements (voir event_store.py)
class EventStore(Protocol):
    """Where processed events are recorded, so a resend or a second worker changes nothing."""

    def claim(self, event_id: str, now: datetime) -> str: ...

    def mark_done(self, event_id: str) -> None: ...

    def release(self, event_id: str) -> None: ...


@dataclass(frozen=True)
class Action:
    """One change to apply, readable in dry-run output and in the logs."""

    kind: str
    target: str
    payload: dict


# Bien : le compte est créé avec l'équipe, les groupes sont calculés par une règle
def scim_user(event: HrisEvent, active: bool) -> dict:
    """Build the SCIM user payload for a joiner (RFC 7643 core and enterprise schemas)."""
    return {
        "schemas": ["urn:ietf:params:scim:schemas:core:2.0:User", ENTERPRISE_SCHEMA],
        "userName": event.email,
        "externalId": event.employee_id,
        "emails": [{"value": event.email, "primary": True}],
        "active": active,
        ENTERPRISE_SCHEMA: {"department": event.team},
    }


# Bien : une fonction pure décide, sans appel réseau, donc facile à tester
def plan_actions(event: HrisEvent, existing: dict | None, now: datetime) -> list[Action]:
    """Decide which SCIM changes an event needs, given the current account."""
    if event.type == "leaver":
        if now < event.effective_at:
            return [Action("defer", event.email, {"until": event.effective_at.isoformat()})]
        if existing is None or existing.get("active") is False:
            return []
        return [Action("deactivate", event.email, {"id": existing["id"]})]
    activate_at = event.effective_at - ACTIVATION_LEAD
    should_be_active = now >= activate_at
    actions = []
    if existing is None:
        actions.append(Action("create", event.email, scim_user(event, active=should_be_active)))
    elif should_be_active and existing.get("active") is False:
        actions.append(Action("activate", event.email, {"id": existing["id"]}))
    if not should_be_active:
        actions.append(Action("defer", event.email, {"until": activate_at.isoformat()}))
    return actions


# Bien : chaque action est journalisée ; en simulation, rien n'est modifié
def apply(actions: list[Action], client: ScimClient, dry_run: bool) -> None:
    """Apply planned actions, or only log them in dry-run mode."""
    for action in actions:
        log.info("action=%s target=%s dry_run=%s", action.kind, action.target, dry_run)
        if dry_run or action.kind == "defer":
            continue
        if action.kind == "create":
            client.create_user(action.payload)
        else:
            client.set_active(action.payload["id"], action.kind == "activate")


# Bien : un événement déjà appliqué est ignoré, le SIRH peut le renvoyer sans risque
def handle_event(
    body: bytes,
    signature: str,
    secret: bytes,
    client: ScimClient,
    store: EventStore,
    now: datetime,
    dry_run: bool = False,
) -> str:
    """Verify, claim, plan and apply one HRIS event; return its outcome."""
    if not verify_signature(body, signature, secret):
        log.warning("signature invalide, événement rejeté")
        return "rejected"
    event = HrisEvent.parse(body)
    claim = store.claim(event.event_id, now)
    if claim == "done":
        log.info("event=%s déjà appliqué", event.event_id)
        return "duplicate"
    if claim == "busy":
        log.info("event=%s déjà en cours de traitement", event.event_id)
        return "busy"
    try:
        actions = plan_actions(event, client.find_by_external_id(event.employee_id), now)
        apply(actions, client, dry_run)
    except Exception:
        log.exception("event=%s échec, événement libéré pour un rejeu", event.event_id)
        store.release(event.event_id)
        raise
    if dry_run or any(a.kind == "defer" for a in actions):
        store.release(event.event_id)
        return "deferred" if any(a.kind == "defer" for a in actions) else "applied"
    store.mark_done(event.event_id)
    return "applied"
