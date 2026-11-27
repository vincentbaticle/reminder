from pathlib import Path

import pytest
import yaml

RESERVED = {"stages", "default", "variables", "workflow", "include"}


# Exemple : le pipeline lu comme GitLab le lit, les jobs séparés des mots-clés globaux
@pytest.fixture(scope="module")
def pipeline() -> dict:
    return yaml.safe_load((Path(__file__).parent / ".gitlab-ci.yml").read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def jobs(pipeline) -> dict:
    return {name: job for name, job in pipeline.items() if name not in RESERVED}


# Bien : chaque job appartient à un stage déclaré
def test_every_job_uses_a_declared_stage(pipeline, jobs):
    assert pipeline["stages"] == ["validate", "test", "package"]
    assert {job["stage"] for job in jobs.values()} <= set(pipeline["stages"])


# Bien : le contrôle le plus rapide est seul dans le premier stage
def test_lint_runs_first(pipeline, jobs):
    first = [name for name, job in jobs.items() if job["stage"] == pipeline["stages"][0]]
    assert first == ["lint"]


# Bien : needs ne pointe que vers des jobs existants d'un stage antérieur
def test_needs_point_to_earlier_jobs(pipeline, jobs):
    order = {stage: index for index, stage in enumerate(pipeline["stages"])}
    for job in jobs.values():
        for needed in job.get("needs", []):
            assert needed in jobs
            assert order[jobs[needed]["stage"]] < order[job["stage"]]
    assert jobs["unit_tests"]["needs"] == ["lint"]
    assert jobs["integration_tests"]["needs"] == ["lint"]


# Bien : un nouveau commit annule l'ancien pipeline, et le cache suit le lockfile
def test_defaults_cancel_and_cache(pipeline):
    default = pipeline["default"]
    assert default["interruptible"] is True
    assert default["cache"]["key"]["files"] == ["composer.lock"]
    assert default["cache"]["paths"] == ["vendor/"]


# Bien : les tests d'intégration tournent dès que le code, leurs tests ou les dépendances changent
def test_integration_tests_watch_code_and_lockfile(jobs):
    changes = jobs["integration_tests"]["rules"][0]["changes"]
    assert {"src/**/*", "tests/integration/**/*", "composer.lock"} <= set(changes)


# Bien : les contrôles rapides tournent toujours, sans règle qui pourrait les sauter
def test_fast_checks_always_run(jobs):
    assert "rules" not in jobs["lint"]
    assert "rules" not in jobs["unit_tests"]


# Bien : l'image n'est construite qu'après les tests, dans le dernier stage
def test_build_comes_last(pipeline, jobs):
    assert jobs["build"]["stage"] == pipeline["stages"][-1]
    assert "$CI_COMMIT_SHA" in jobs["build"]["script"][0]
