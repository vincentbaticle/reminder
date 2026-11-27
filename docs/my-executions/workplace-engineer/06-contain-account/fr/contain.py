"""Contain a compromised employee account, step by step, and record every result."""

import logging
from collections.abc import Callable
from datetime import UTC, datetime
from typing import Any

log = logging.getLogger("contain")


# Bien : chaque étape est indépendante ; un échec n'empêche pas les suivantes
def run_step(name: str, step: Callable[[], object], report: list[dict]) -> None:
    """Run one containment step and record its outcome with a timestamp."""
    started = datetime.now(UTC).isoformat()
    try:
        step()
        report.append({"step": name, "at": started, "ok": True})
    except Exception as error:  # noqa: BLE001, chaque échec est consigné et signalé
        log.error("étape %s en échec : %s", name, error)
        report.append({"step": name, "at": started, "ok": False, "error": str(error)})


# Bien : contenir dans l'ordre, puis préserver les preuves, sans rien supprimer
def contain(workplace: Any, email: str, since: datetime, incident_id: str) -> list[dict]:
    """Suspend, revoke, clean persistence and export evidence for one account."""
    user = workplace.idp.get_user(email)
    report: list[dict] = []
    run_step("suspendre", lambda: workplace.idp.suspend_user(user.id), report)
    run_step("révoquer sessions et jetons",
             lambda: workplace.idp.revoke_sessions(user.id, include_oauth_tokens=True), report)
    run_step("révoquer sessions de la suite",
             lambda: workplace.mail.revoke_sessions(email), report)
    run_step("retirer MFA récentes",
             lambda: workplace.idp.remove_factors(user.id, registered_after=since), report)
    run_step("retirer consentements OAuth récents",
             lambda: workplace.mail.remove_oauth_grants(email, granted_after=since), report)
    run_step("exporter puis supprimer règles de transfert",
             lambda: workplace.mail.export_and_delete_forwarding_rules(email, incident_id), report)
    run_step("exporter journaux",
             lambda: workplace.audit.export(email, since=since, case=incident_id), report)
    workplace.tickets.attach(incident_id, report)
    return report
