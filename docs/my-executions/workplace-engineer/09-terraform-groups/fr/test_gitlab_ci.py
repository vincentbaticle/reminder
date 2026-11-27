"""Check the structure of .gitlab-ci.yml: where the check runs, and when apply can run."""

from pathlib import Path

import pytest
import yaml

CI = yaml.safe_load((Path(__file__).parent / ".gitlab-ci.yml").read_text(encoding="utf-8"))
JOBS = {name: job for name, job in CI.items() if isinstance(job, dict) and "script" in job}


def resolved(name: str) -> dict:
    """A job with the keys of its template, like GitLab's extends."""
    job = JOBS[name]
    return {**CI.get(job.get("extends", ""), {}), **job}


def image_name(job: dict) -> str:
    """The image of a job, in its short or long form."""
    image = job["image"]
    return image["name"] if isinstance(image, dict) else image


# Bien : aucun job qui lance Python ne tourne dans l'image Terraform, qui n'a pas Python
@pytest.mark.parametrize("name", sorted(JOBS))
def test_python_never_runs_in_the_terraform_image(name: str) -> None:
    job = resolved(name)
    if any("python" in line for line in job["script"]):
        assert not image_name(job).startswith("hashicorp/terraform")


# Bien : l'image Terraform a son point d'entrée vidé, sinon GitLab ne peut pas lancer le script
def test_terraform_jobs_override_the_entrypoint() -> None:
    for name in JOBS:
        job = resolved(name)
        if image_name(job).startswith("hashicorp/terraform"):
            assert job["image"]["entrypoint"] == [""], name


# Bien : le contrôle lit le plan JSON produit par le job plan
def test_check_reads_the_plan_artifact() -> None:
    assert "plan.json" in JOBS["plan"]["artifacts"]["paths"]
    assert JOBS["check"]["needs"] == ["plan"]
    assert "python3 check_plan.py plan.json" in JOBS["check"]["script"]


# Bien : apply attend le contrôle, ne tourne que sur la branche principale, et à la main
def test_apply_is_manual_on_main_after_the_check() -> None:
    apply = JOBS["apply"]
    assert "check" in apply["needs"]
    assert apply["rules"] == [{"if": "$CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH", "when": "manual"}]
    assert "terraform apply -input=false plan.tfplan" in apply["script"]
