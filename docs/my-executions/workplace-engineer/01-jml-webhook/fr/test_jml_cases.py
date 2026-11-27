"""More cases for the lifecycle job: on-time leaver, early joiner, changed email, bad input."""

from datetime import UTC, datetime

import pytest
from jml import HrisEvent, handle_event
from test_jml import SECRET, FakeScim, event, signed

LEAVE_TIME = datetime(2026, 11, 30, 18, 0, tzinfo=UTC)


# Bien : à l'heure du départ, le compte est désactivé et gardé, pas supprimé
def test_leaver_on_time_is_deactivated_not_deleted() -> None:
    scim = FakeScim()
    scim.create_user({"externalId": "hris-10051", "active": True})
    body, sig = signed(event("leaver", "2026-11-30T18:00:00+00:00"))
    assert handle_event(body, sig, SECRET, scim, set(), LEAVE_TIME) == "applied"
    assert scim.users["u1"]["active"] is False


# Bien : une arrivée saisie trois semaines avant crée un compte inactif, rejoué puis activé la veille au soir
def test_early_joiner_is_created_inactive_then_activated_the_evening_before() -> None:
    scim, processed = FakeScim(), set()
    body, sig = signed(event("joiner", "2026-12-07T09:00:00+00:00", event_id="evt-7"))
    entered = datetime(2026, 11, 16, 10, 0, tzinfo=UTC)
    assert handle_event(body, sig, SECRET, scim, processed, entered) == "deferred"
    assert scim.users["u1"]["active"] is False and processed == set()
    evening_before = datetime(2026, 12, 6, 18, 0, tzinfo=UTC)
    assert handle_event(body, sig, SECRET, scim, processed, evening_before) == "applied"
    assert scim.users["u1"]["active"] is True and len(scim.users) == 1


# Bien : une adresse mail changée retrouve le même compte, par l'identifiant du SIRH
def test_changed_email_still_finds_the_account() -> None:
    scim = FakeScim()
    scim.create_user({"externalId": "hris-10051", "userName": "grace@acme.example", "active": True})
    renamed = {**event("leaver", "2026-11-30T18:00:00+00:00"), "email": "Grace.Hopper@acme.example"}
    body, sig = signed(renamed)
    handle_event(body, sig, SECRET, scim, set(), LEAVE_TIME)
    assert len(scim.users) == 1 and scim.users["u1"]["active"] is False


# Bien : un employee_id piégé est refusé avant d'atteindre le filtre SCIM
def test_injected_employee_id_is_refused() -> None:
    raw = event("leaver", "2026-11-30T18:00:00+00:00")
    raw["employee_id"] = 'x" or userName pr "'
    with pytest.raises(ValueError, match="employee_id"):
        HrisEvent.parse(signed(raw)[0])
