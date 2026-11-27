"""Tests for the offboarding plan: order of the tasks, sole owners, legal hold."""

from grace_plan import GRACE_ACCOUNTS
from offboarding_plan import AppAccount, plan

LEAVER, MANAGER = "grace@acme.example", "ada@acme.example"


def actions(tasks: list) -> list[str]:
    """Only the action texts, in order."""
    return [task.action for task in tasks]


# Good: the administration of the survey tool is transferred before any suspension
def test_transfer_comes_before_any_deactivation() -> None:
    tasks = plan(LEAVER, MANAGER, GRACE_ACCOUNTS, legal_hold=False)
    transfer = actions(tasks).index("transfer administration of surveys to ada@acme.example")
    suspend = next(i for i, task in enumerate(tasks) if task.action.startswith("suspend"))
    assert transfer < suspend and tasks[transfer].when == "D-5"


# Good: an application without SCIM gets a deactivation task, an application with SCIM a check
def test_each_app_gets_the_task_of_its_case() -> None:
    tasks = actions(plan(LEAVER, MANAGER, GRACE_ACCOUNTS, legal_hold=False))
    assert "check SCIM deactivation in suite" in tasks
    assert "deactivate the account in bi (no SCIM)" in tasks
    assert not any("SCIM deactivation in bi" in task for task in tasks)


# Good: nothing is deleted on the leaving day, and a legal hold blocks deletion
def test_nothing_is_deleted_on_the_day_and_legal_hold_blocks_deletion() -> None:
    normal = plan(LEAVER, MANAGER, GRACE_ACCOUNTS, legal_hold=False)
    held = plan(LEAVER, MANAGER, GRACE_ACCOUNTS, legal_hold=True)
    assert [t.when for t in normal if "delete" in t.action] == ["D+60"]
    assert held[-1].action == "keep: legal hold in progress (grace@acme.example)"


# Good: with no sole-owner application, the plan starts right away with the suspension
def test_no_sole_owner_means_no_transfer_task() -> None:
    tasks = plan(LEAVER, MANAGER, [AppAccount("suite", True, True, False)], legal_hold=False)
    assert tasks[0].when == "D0 18:00"
