"""More cases for the lifecycle job: on-time leaver, early joiner, changed email, bad input, restart, concurrency, partial failure."""

from datetime import UTC, datetime

import pytest
from event_store import SqliteEventStore
from jml import HrisEvent, handle_event
from test_jml import NOW, SECRET, FakeScim, event, signed

LEAVE_TIME = datetime(2026, 11, 30, 18, 0, tzinfo=UTC)


# Bien : à l'heure du départ, le compte est désactivé et gardé, pas supprimé
def test_leaver_on_time_is_deactivated_not_deleted() -> None:
    scim = FakeScim()
    scim.create_user({"externalId": "hris-10051", "active": True})
    body, sig = signed(event("leaver", "2026-11-30T18:00:00+00:00"))
    assert handle_event(body, sig, SECRET, scim, SqliteEventStore(), LEAVE_TIME) == "applied"
    assert scim.users["u1"]["active"] is False


# Bien : une arrivée saisie trois semaines avant crée un compte inactif, rejoué puis activé la veille au soir
def test_early_joiner_is_created_inactive_then_activated_the_evening_before() -> None:
    scim, store = FakeScim(), SqliteEventStore()
    body, sig = signed(event("joiner", "2026-12-07T09:00:00+00:00", event_id="evt-7"))
    entered = datetime(2026, 11, 16, 10, 0, tzinfo=UTC)
    assert handle_event(body, sig, SECRET, scim, store, entered) == "deferred"
    assert scim.users["u1"]["active"] is False and store.status("evt-7") is None
    evening_before = datetime(2026, 12, 6, 18, 0, tzinfo=UTC)
    assert handle_event(body, sig, SECRET, scim, store, evening_before) == "applied"
    assert scim.users["u1"]["active"] is True and len(scim.users) == 1


# Bien : une adresse mail changée retrouve le même compte, par l'identifiant du SIRH
def test_changed_email_still_finds_the_account() -> None:
    scim = FakeScim()
    scim.create_user({"externalId": "hris-10051", "userName": "grace@acme.example", "active": True})
    renamed = {**event("leaver", "2026-11-30T18:00:00+00:00"), "email": "Grace.Hopper@acme.example"}
    body, sig = signed(renamed)
    handle_event(body, sig, SECRET, scim, SqliteEventStore(), LEAVE_TIME)
    assert len(scim.users) == 1 and scim.users["u1"]["active"] is False


# Bien : un employee_id piégé est refusé avant d'atteindre le filtre SCIM
def test_injected_employee_id_is_refused() -> None:
    raw = event("leaver", "2026-11-30T18:00:00+00:00")
    raw["employee_id"] = 'x" or userName pr "'
    with pytest.raises(ValueError, match="employee_id"):
        HrisEvent.parse(signed(raw)[0])


# Bien : après un redémarrage, l'événement déjà appliqué reste connu, grâce à la table
def test_applied_event_survives_a_restart(tmp_path) -> None:
    db = str(tmp_path / "events.db")
    scim = FakeScim()
    body, sig = signed(event("joiner", "2026-12-01T09:00:00+00:00"))
    assert handle_event(body, sig, SECRET, scim, SqliteEventStore(db), NOW) == "applied"
    assert handle_event(body, sig, SECRET, scim, SqliteEventStore(db), NOW) == "duplicate"
    assert len(scim.users) == 1


# Bien : deux workers reçoivent le même événement en même temps, un seul le traite
def test_second_worker_sees_the_event_busy(tmp_path) -> None:
    db = str(tmp_path / "events.db")
    assert SqliteEventStore(db).claim("evt-1", NOW) == "claimed"
    body, sig = signed(event("joiner", "2026-12-01T09:00:00+00:00"))
    scim = FakeScim()
    assert handle_event(body, sig, SECRET, scim, SqliteEventStore(db), NOW) == "busy"
    assert scim.users == {}


# Exemple : un faux SCIM qui crée le compte puis perd la réponse, comme un délai dépassé
class TimeoutAfterCreate(FakeScim):
    """Creates the user, then raises once, like a response lost on the network."""

    def __init__(self) -> None:
        super().__init__()
        self.failed = False

    def create_user(self, payload: dict) -> dict:
        """Store the user, then fail the first call."""
        user = super().create_user(payload)
        if not self.failed:
            self.failed = True
            raise TimeoutError("réponse perdue")
        return user


# Bien : un échec à mi-chemin libère l'événement, et le rejeu repart de l'état réel sans doublon
def test_partial_failure_is_retried_without_duplicate() -> None:
    scim, store = TimeoutAfterCreate(), SqliteEventStore()
    body, sig = signed(event("joiner", "2026-12-01T09:00:00+00:00"))
    with pytest.raises(TimeoutError):
        handle_event(body, sig, SECRET, scim, store, NOW)
    assert store.status("evt-1") is None
    assert handle_event(body, sig, SECRET, scim, store, NOW) == "applied"
    assert len(scim.users) == 1 and store.status("evt-1") == "done"
