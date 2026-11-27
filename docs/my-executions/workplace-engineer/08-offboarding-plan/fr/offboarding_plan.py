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


# Bien : transférer la propriété avant toute désactivation, et ne rien supprimer le jour même
def plan(leaver: str, manager: str, accounts: list[AppAccount], legal_hold: bool) -> list[Task]:
    """Return the ordered tasks for a leaver, from transfers to final deletion."""
    tasks = [
        Task(f"J{offset}", f"transférer l'administration de {acc.app} à {manager}")
        for acc, offset in ((a, "-5") for a in accounts if a.sole_owner)
    ]
    tasks.append(Task("J0 18:00", f"suspendre {leaver}, révoquer sessions et jetons"))
    tasks += [
        Task("J0 18:05", f"vérifier la désactivation par SCIM dans {acc.app}")
        for acc in accounts if acc.has_scim
    ]
    tasks += [
        Task("J0 18:05", f"désactiver le compte de {acc.app} (pas de SCIM)")
        for acc in accounts if not acc.has_scim
    ]
    tasks += [
        Task("J+1", f"transférer les fichiers et partager la boîte de {leaver} à {manager}"),
        Task("J+1", "vérifier qu'aucun compte actif ne reste, comptes locaux compris"),
    ]
    final = "garder : conservation légale en cours" if legal_hold else "archiver puis supprimer"
    tasks.append(Task("J+60", f"{final} ({leaver})"))
    return tasks
