"""Tests for the faster .gitlab-ci.yml of my-api."""

from pathlib import Path

import pytest
import yaml
from ci_critical_path import critical_path, load_pipeline, runs_for_changes

HERE = Path(__file__).parent
BEFORE = HERE / ".gitlab-ci.before.yml"
AFTER = HERE / ".gitlab-ci.yml"


# Exemple : les jobs de la nouvelle version, lus une fois
@pytest.fixture(scope="module")
def jobs() -> dict[str, dict]:
    """Jobs of the recommended pipeline."""
    return load_pipeline(AFTER)[1]


# Bien : le chemin critique passe de 28 minutes à moins de 5, avec les durées d'exemple de l'énoncé
def test_critical_path_goes_from_28_to_about_5_minutes():
    """Before: 3 + 4 + 15 + 6 in series. After: cached install, then the longest of lint, one shard, image."""
    before = critical_path(BEFORE, {"install": 3, "lint": 4, "tests": 15, "build-image": 6})
    after = critical_path(AFTER, {"lint": 0.5 + 4, "tests": 0.5 + 15 / 4, "build-image": 2.5})

    assert before == 28
    assert after <= 5


# Bien : lint, tests et image démarrent ensemble, aucun n'attend un stage précédent
def test_every_job_starts_without_waiting(jobs):
    """Each job declares needs: []."""
    assert {name: job["needs"] for name, job in jobs.items()} == {"lint": [], "tests": [], "build-image": []}


# Bien : le cache suit le lockfile et garde le cache de téléchargement de uv, pas la venv
def test_cache_is_keyed_on_the_lockfile_and_skips_the_venv():
    """The cache key is uv.lock, and .venv is never cached."""
    config = yaml.safe_load(AFTER.read_text(encoding="utf-8"))
    cache = config[".python"]["cache"]

    assert cache["key"]["files"] == ["uv.lock"]
    assert cache["paths"] == [config["variables"]["UV_CACHE_DIR"] + "/"]
    assert ".venv" not in str(cache)
    assert "uv sync --frozen" in config[".python"]["before_script"]


# Bien : quatre shards, chacun reçoit son numéro, le rapport JUnit est gardé même en cas d'échec
def test_tests_are_split_in_four_shards_with_a_junit_report(jobs):
    """parallel: 4, pytest-split arguments and an always-kept JUnit report."""
    tests = jobs["tests"]
    command = " ".join(tests["script"])

    assert tests["parallel"] == 4
    assert '--splits "$CI_NODE_TOTAL"' in command
    assert '--group "$CI_NODE_INDEX"' in command
    assert tests["artifacts"]["when"] == "always"
    assert tests["artifacts"]["reports"]["junit"] == "report.xml"


# Bien : une MR de documentation ne construit pas d'image, une MR de code oui
@pytest.mark.parametrize(
    ("changed_files", "builds"),
    [
        (["README.md", "docs/setup.md"], False),
        (["src/my_api/main.py"], True),
        (["uv.lock"], True),
    ],
)
def test_image_is_built_only_when_code_or_dependencies_change(jobs, changed_files, builds):
    """rules: changes keeps the image job out of documentation-only pipelines."""
    assert runs_for_changes(jobs["build-image"], changed_files) is builds


# Bien : un nouveau push annule l'ancien pipeline
def test_pipelines_are_interruptible():
    """default: interruptible is true for every job."""
    config = yaml.safe_load(AFTER.read_text(encoding="utf-8"))

    assert config["default"]["interruptible"] is True
