"""Tests for the containment script, with a fake admin client that records every call."""

import logging
from datetime import UTC, datetime
from types import SimpleNamespace

import pytest
from contain import contain

SINCE = datetime(2026, 11, 26, 0, 0, tzinfo=UTC)
FAILING_CALL = "mail.remove_oauth_grants"


# Exemple : un faux client d'administration ; chaque appel est noté, un appel choisi échoue
class FakeWorkplace:
    """Stand-in for the admin APIs of the identity provider, the mail suite, the audit log and the tickets."""

    def __init__(self, failing: str | None = None) -> None:
        self.calls: list[str] = []
        self.attached: list[dict] = []
        self.failing = failing
        self.idp = self._service("idp", ["suspend_user", "revoke_sessions", "remove_factors"])
        self.idp.get_user = lambda email: SimpleNamespace(id="00u5grace", email=email)
        self.mail = self._service(
            "mail", ["revoke_sessions", "remove_oauth_grants", "export_and_delete_forwarding_rules"]
        )
        self.audit = self._service("audit", ["export"])
        self.tickets = SimpleNamespace(attach=lambda incident_id, report: self.attached.extend(report))

    def _service(self, prefix: str, methods: list[str]) -> SimpleNamespace:
        return SimpleNamespace(**{name: self._recorder(f"{prefix}.{name}") for name in methods})

    def _recorder(self, call: str):
        def record(*args: object, **kwargs: object) -> None:
            self.calls.append(call)
            if call == self.failing:
                raise TimeoutError("API d'administration indisponible")

        return record


# Bien : tout est contenu dans l'ordre, et rien n'est supprimé
def test_contains_in_order_without_deleting() -> None:
    workplace = FakeWorkplace()
    report = contain(workplace, "grace@acme.example", SINCE, "INC-42")
    assert workplace.calls == [
        "idp.suspend_user",
        "idp.revoke_sessions",
        "mail.revoke_sessions",
        "idp.remove_factors",
        "mail.remove_oauth_grants",
        "mail.export_and_delete_forwarding_rules",
        "audit.export",
    ]
    assert not any("delete_user" in call for call in workplace.calls)
    assert all(step["ok"] for step in report)


# Bien : une étape en échec est consignée, et les suivantes s'exécutent quand même
def test_a_failing_step_does_not_stop_the_next_ones(caplog: pytest.LogCaptureFixture) -> None:
    workplace = FakeWorkplace(failing=FAILING_CALL)
    with caplog.at_level(logging.ERROR, logger="contain"):
        report = contain(workplace, "grace@acme.example", SINCE, "INC-42")
    failed = [step for step in report if not step["ok"]]
    assert len(failed) == 1 and "indisponible" in failed[0]["error"]
    assert workplace.calls[-2:] == ["mail.export_and_delete_forwarding_rules", "audit.export"]
    assert "indisponible" in caplog.text


# Bien : le rapport complet, horodaté, est joint à l'incident
def test_report_is_attached_to_the_incident() -> None:
    workplace = FakeWorkplace(failing=FAILING_CALL)
    report = contain(workplace, "grace@acme.example", SINCE, "INC-42")
    assert workplace.attached == report and len(report) == 7
    assert all(datetime.fromisoformat(step["at"]).tzinfo is not None for step in report)
