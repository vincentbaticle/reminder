"""Tests for the CI of the service template."""

from pathlib import Path

import yaml

CI = yaml.safe_load((Path(__file__).parent / "template" / ".gitlab-ci.yml").read_text(encoding="utf-8"))


# Good: each Python version the template offers generates and tests its own project
def test_each_python_answer_is_generated_and_tested():
    """The matrix covers 3.11 and 3.12, and passes the answer to copier."""
    job = CI["generate-and-test"]
    script = " ".join(job["script"])

    assert job["parallel"]["matrix"] == [{"PYTHON_VERSION": ["3.11", "3.12"]}]
    assert '--data python_version="$PYTHON_VERSION"' in script


# Good: the project generated from the current commit passes its own lint and tests
def test_generated_project_runs_its_own_checks():
    """copier copies HEAD, not the last tag, then the generated project runs ruff and pytest."""
    script = CI["generate-and-test"]["script"]

    assert any("copier copy" in line and "--vcs-ref HEAD" in line for line in script)
    assert script[-3:] == ["uv sync", "uv run ruff check .", "uv run pytest"]


# Good: a version is only released on a tag
def test_release_runs_only_on_tags():
    """The release job has a single rule on CI_COMMIT_TAG, after the test stage."""
    assert CI["release"]["rules"] == [{"if": "$CI_COMMIT_TAG"}]
    assert CI["stages"] == ["test", "release"]
