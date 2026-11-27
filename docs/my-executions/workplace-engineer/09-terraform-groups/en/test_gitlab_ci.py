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


# Good: no job that runs Python runs in the Terraform image, which has no Python
@pytest.mark.parametrize("name", sorted(JOBS))
def test_python_never_runs_in_the_terraform_image(name: str) -> None:
    job = resolved(name)
    if any("python" in line for line in job["script"]):
        assert not image_name(job).startswith("hashicorp/terraform")


# Good: the Terraform image has its entrypoint emptied, otherwise GitLab cannot start the script
def test_terraform_jobs_override_the_entrypoint() -> None:
    for name in JOBS:
        job = resolved(name)
        if image_name(job).startswith("hashicorp/terraform"):
            assert job["image"]["entrypoint"] == [""], name


# Good: the check reads the JSON plan produced by the plan job
def test_check_reads_the_plan_artifact() -> None:
    assert "plan.json" in JOBS["plan"]["artifacts"]["paths"]
    assert JOBS["check"]["needs"] == ["plan"]
    assert "python3 check_plan.py plan.json" in JOBS["check"]["script"]


# Good: apply waits for the check, runs only on the main branch, and by hand
def test_apply_is_manual_on_main_after_the_check() -> None:
    apply = JOBS["apply"]
    assert "check" in apply["needs"]
    assert apply["rules"] == [{"if": "$CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH", "when": "manual"}]
    assert "terraform apply -input=false plan.tfplan" in apply["script"]
