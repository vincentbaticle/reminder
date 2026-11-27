"""Tests for check_plan, on plans in the JSON format of terraform show -json."""

import json
from pathlib import Path

import pytest
from check_plan import main, protected_deletions


def change(address: str, actions: list[str]) -> dict:
    """One entry of resource_changes, reduced to the fields the check reads."""
    resource_type = address.split(".")[0]
    return {"address": address, "type": resource_type, "change": {"actions": actions}}


# Example: a key renamed in local.teams, seen by Terraform as destroy then create
RENAME = {
    "format_version": "1.2",
    "resource_changes": [
        change('okta_group.team["team-core"]', ["delete", "create"]),
        change('okta_group_rule.team["team-core"]', ["delete", "create"]),
        change('okta_app_group_assignment.team["team-core/bi"]', ["delete", "create"]),
        change('okta_group.team["team-data"]', ["no-op"]),
    ],
}

# Example: an application added to team-core and a changed description
SAFE = {
    "format_version": "1.2",
    "resource_changes": [
        change('okta_app_group_assignment.team["team-core/warehouse"]', ["create"]),
        change('okta_group.team["team-core"]', ["update"]),
        change('okta_app_group_assignment.team["team-data/expenses"]', ["delete"]),
    ],
}


# Good: the rename is caught, group and rule, but not the assignment, which is not protected
def test_rename_is_caught() -> None:
    assert protected_deletions(RENAME) == ['okta_group.team["team-core"]', 'okta_group_rule.team["team-core"]']


# Good: a "create first" replacement is a deletion too
def test_create_before_destroy_is_caught() -> None:
    plan = {"resource_changes": [change('okta_group.team["team-core"]', ["create", "delete"])]}
    assert protected_deletions(plan) == ['okta_group.team["team-core"]']


# Good: additions, updates and removing an assignment pass unblocked
def test_safe_changes_pass() -> None:
    assert protected_deletions(SAFE) == []


# Good: the exit code blocks the MR, and the message names the resource
@pytest.mark.parametrize(("plan", "code"), [(RENAME, 1), (SAFE, 0), ({"format_version": "1.2"}, 0)])
def test_exit_code(tmp_path: Path, capsys: pytest.CaptureFixture[str], plan: dict, code: int) -> None:
    path = tmp_path / "plan.json"
    path.write_text(json.dumps(plan), encoding="utf-8")
    assert main(str(path)) == code
    assert ("okta_group_rule.team" in capsys.readouterr().out) is (code == 1)
