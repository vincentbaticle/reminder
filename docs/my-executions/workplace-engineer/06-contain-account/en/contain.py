"""Contain a compromised employee account, step by step, and record every result."""

import logging
from collections.abc import Callable
from datetime import UTC, datetime
from typing import Any

log = logging.getLogger("contain")


# Good: each step is independent; a failure does not stop the next ones
def run_step(name: str, step: Callable[[], object], report: list[dict]) -> None:
    """Run one containment step and record its outcome with a timestamp."""
    started = datetime.now(UTC).isoformat()
    try:
        step()
        report.append({"step": name, "at": started, "ok": True})
    except Exception as error:  # noqa: BLE001, every failure is recorded and reported
        log.error("step %s failed: %s", name, error)
        report.append({"step": name, "at": started, "ok": False, "error": str(error)})


# Good: contain in order, then preserve evidence, without deleting anything
def contain(workplace: Any, email: str, since: datetime, incident_id: str) -> list[dict]:
    """Suspend, revoke, clean persistence and export evidence for one account."""
    user = workplace.idp.get_user(email)
    report: list[dict] = []
    run_step("suspend", lambda: workplace.idp.suspend_user(user.id), report)
    run_step("revoke sessions and tokens",
             lambda: workplace.idp.revoke_sessions(user.id, include_oauth_tokens=True), report)
    run_step("revoke suite sessions",
             lambda: workplace.mail.revoke_sessions(email), report)
    run_step("remove recent MFA",
             lambda: workplace.idp.remove_factors(user.id, registered_after=since), report)
    run_step("remove recent OAuth consents",
             lambda: workplace.mail.remove_oauth_grants(email, granted_after=since), report)
    run_step("export then delete forwarding rules",
             lambda: workplace.mail.export_and_delete_forwarding_rules(email, incident_id), report)
    run_step("export logs",
             lambda: workplace.audit.export(email, since=since, case=incident_id), report)
    workplace.tickets.attach(incident_id, report)
    return report
