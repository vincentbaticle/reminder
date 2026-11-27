"""Build an ordered offboarding plan for one leaver, from the application inventory."""

from dataclasses import dataclass


@dataclass(frozen=True)
class AppAccount:
    """One account of the leaver in one application."""

    app: str
    has_sso: bool
    has_scim: bool
    sole_owner: bool


@dataclass(frozen=True)
class Task:
    """One offboarding task, in execution order."""

    when: str
    action: str


# Good: transfer ownership before any deactivation, and delete nothing on the day
def plan(leaver: str, manager: str, accounts: list[AppAccount], legal_hold: bool) -> list[Task]:
    """Return the ordered tasks for a leaver, from transfers to final deletion."""
    tasks = [
        Task(f"D{offset}", f"transfer administration of {acc.app} to {manager}")
        for acc, offset in ((a, "-5") for a in accounts if a.sole_owner)
    ]
    tasks.append(Task("D0 18:00", f"suspend {leaver}, revoke sessions and tokens"))
    tasks += [
        Task("D0 18:05", f"check SCIM deactivation in {acc.app}")
        for acc in accounts if acc.has_scim
    ]
    tasks += [
        Task("D0 18:05", f"deactivate the account in {acc.app} (no SCIM)")
        for acc in accounts if not acc.has_scim
    ]
    tasks += [
        Task("D+1", f"transfer the files and share the mailbox of {leaver} with {manager}"),
        Task("D+1", "check that no active account remains, local accounts included"),
    ]
    final = "keep: legal hold in progress" if legal_hold else "archive then delete"
    tasks.append(Task("D+60", f"{final} ({leaver})"))
    return tasks
