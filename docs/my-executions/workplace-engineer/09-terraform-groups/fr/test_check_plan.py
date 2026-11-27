"""Tests for check_plan, on plans in the JSON format of terraform show -json."""

import json
from pathlib import Path

import pytest
from check_plan import main, protected_deletions


def change(address: str, actions: list[str]) -> dict:
    """One entry of resource_changes, reduced to the fields the check reads."""
    resource_type = address.split(".")[0]
    return {"address": address, "type": resource_type, "change": {"actions": actions}}


# Exemple : un renommage de clé dans local.teams, vu par Terraform comme détruire puis recréer
RENAME = {
    "format_version": "1.2",
    "resource_changes": [
        change('okta_group.team["team-core"]', ["delete", "create"]),
        change('okta_group_rule.team["team-core"]', ["delete", "create"]),
        change('okta_app_group_assignment.team["team-core/bi"]', ["delete", "create"]),
        change('okta_group.team["team-data"]', ["no-op"]),
    ],
}

# Exemple : une application ajoutée à team-core et une description modifiée
SAFE = {
    "format_version": "1.2",
    "resource_changes": [
        change('okta_app_group_assignment.team["team-core/warehouse"]', ["create"]),
        change('okta_group.team["team-core"]', ["update"]),
        change('okta_app_group_assignment.team["team-data/expenses"]', ["delete"]),
    ],
}


# Bien : le renommage est attrapé, groupe et règle, mais pas l'affectation qui n'est pas protégée
def test_rename_is_caught() -> None:
    assert protected_deletions(RENAME) == ['okta_group.team["team-core"]', 'okta_group_rule.team["team-core"]']


# Bien : un remplacement « créer d'abord » est aussi une suppression
def test_create_before_destroy_is_caught() -> None:
    plan = {"resource_changes": [change('okta_group.team["team-core"]', ["create", "delete"])]}
    assert protected_deletions(plan) == ['okta_group.team["team-core"]']


# Bien : ajouts, mises à jour et retrait d'une affectation passent sans blocage
def test_safe_changes_pass() -> None:
    assert protected_deletions(SAFE) == []


# Bien : le code de sortie bloque la MR, et le message nomme la ressource
@pytest.mark.parametrize(("plan", "code"), [(RENAME, 1), (SAFE, 0), ({"format_version": "1.2"}, 0)])
def test_exit_code(tmp_path: Path, capsys: pytest.CaptureFixture[str], plan: dict, code: int) -> None:
    path = tmp_path / "plan.json"
    path.write_text(json.dumps(plan), encoding="utf-8")
    assert main(str(path)) == code
    assert ("okta_group_rule.team" in capsys.readouterr().out) is (code == 1)
