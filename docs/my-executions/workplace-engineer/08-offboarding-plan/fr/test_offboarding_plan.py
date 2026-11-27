"""Tests for the offboarding plan: order of the tasks, sole owners, legal hold."""

from grace_plan import GRACE_ACCOUNTS
from offboarding_plan import AppAccount, plan

LEAVER, MANAGER = "grace@acme.example", "ada@acme.example"


def actions(tasks: list) -> list[str]:
    """Only the action texts, in order."""
    return [task.action for task in tasks]


# Bien : l'administration de l'outil de sondage est transférée avant toute suspension
def test_transfer_comes_before_any_deactivation() -> None:
    tasks = plan(LEAVER, MANAGER, GRACE_ACCOUNTS, legal_hold=False)
    transfer = actions(tasks).index("transférer l'administration de sondages à ada@acme.example")
    suspend = next(i for i, task in enumerate(tasks) if task.action.startswith("suspendre"))
    assert transfer < suspend and tasks[transfer].when == "J-5"


# Bien : une application sans SCIM reçoit une tâche de désactivation, une application avec SCIM une vérification
def test_each_app_gets_the_task_of_its_case() -> None:
    tasks = actions(plan(LEAVER, MANAGER, GRACE_ACCOUNTS, legal_hold=False))
    assert "vérifier la désactivation par SCIM dans suite" in tasks
    assert "désactiver le compte de bi (pas de SCIM)" in tasks
    assert not any("SCIM dans bi" in task for task in tasks)


# Bien : rien n'est supprimé le jour du départ, et une conservation légale bloque la suppression
def test_nothing_is_deleted_on_the_day_and_legal_hold_blocks_deletion() -> None:
    normal = plan(LEAVER, MANAGER, GRACE_ACCOUNTS, legal_hold=False)
    held = plan(LEAVER, MANAGER, GRACE_ACCOUNTS, legal_hold=True)
    assert [t.when for t in normal if "supprimer" in t.action] == ["J+60"]
    assert held[-1].action == "garder : conservation légale en cours (grace@acme.example)"


# Bien : sans application à seule propriétaire, le plan commence directement par la suspension
def test_no_sole_owner_means_no_transfer_task() -> None:
    tasks = plan(LEAVER, MANAGER, [AppAccount("suite", True, True, False)], legal_hold=False)
    assert tasks[0].when == "J0 18:00"
