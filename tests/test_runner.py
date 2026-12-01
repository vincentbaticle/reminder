"""Unit tests of tools/my_executions.py on small exercises written in a temporary folder."""

import json
import textwrap
from pathlib import Path

import my_executions
import pytest
from my_executions import catalog, command_for, load_exercises, main, run, run_step

MANIFEST = """
title.fr = "Titre"
title.en = "Title"
page = "entretiens/demo/exercices"
anchor.fr = "exercice-1-titre"
anchor.en = "exercise-1-title"
runtime = "{runtime}"
packages = []
{extra}
[[steps]]
run = "pytest"
"""


def make_exercise(root: Path, exercise_id: str, files: dict[str, str], runtime: str = "browser", extra: str = "",
                  steps: str = "") -> Path:
    """Write an exercise folder with the same files in fr/ and en/."""
    folder = root / exercise_id
    for lang in ("fr", "en"):
        for name, content in files.items():
            path = folder / lang / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(textwrap.dedent(content), encoding="utf-8")
    (folder / "exercise.toml").write_text(MANIFEST.format(runtime=runtime, extra=extra) + steps, encoding="utf-8")
    return folder


PASSING_TEST = "def test_ok():\n    assert 1 + 1 == 2\n"
FAILING_TEST = "def test_ko():\n    assert 1 + 1 == 3\n"


def test_load_exercises_reads_manifests_in_order(tmp_path):
    make_exercise(tmp_path, "zeta/02-b", {"test_a.py": PASSING_TEST})
    make_exercise(tmp_path, "alpha/01-a", {"test_a.py": PASSING_TEST}, runtime="docker", extra='requires = "Postgres"')
    exercises = load_exercises(tmp_path)
    assert [e.id for e in exercises] == ["alpha/01-a", "zeta/02-b"]
    assert exercises[0].runtime == "docker"
    assert exercises[0].requires == "Postgres"
    assert exercises[1].steps == [{"run": "pytest"}]


def test_files_skip_caches_and_keep_dotfiles_and_subfolders(tmp_path):
    folder = make_exercise(tmp_path, "demo/01-a", {"test_a.py": PASSING_TEST, ".gitlab-ci.yml": "a: 1\n",
                                                   "data/rows.csv": "id\n1\n"})
    (folder / "fr" / "__pycache__").mkdir()
    (folder / "fr" / "__pycache__" / "x.pyc").write_bytes(b"0")
    (folder / "fr" / ".ruff_cache").mkdir()
    (folder / "fr" / ".ruff_cache" / "CACHEDIR.TAG").write_text("x")
    assert load_exercises(tmp_path)[0].files("fr") == [".gitlab-ci.yml", "data/rows.csv", "test_a.py"]


def test_catalog_entry_has_everything_the_browser_needs(tmp_path):
    make_exercise(tmp_path, "demo/01-a", {"test_a.py": PASSING_TEST})
    data = catalog(tmp_path)
    assert data["pyodide"] == my_executions.PYODIDE_VERSION
    entry = data["exercises"][0]
    assert entry["id"] == "demo/01-a"
    assert entry["role"] == "demo"
    assert entry["anchor"] == {"fr": "exercice-1-titre", "en": "exercise-1-title"}
    assert entry["files"] == {"fr": ["test_a.py"], "en": ["test_a.py"]}
    json.dumps(data)


@pytest.mark.parametrize(
    ("step", "expected_tail"),
    [
        ("pytest", ["-m", "pytest", "-q", "-p", "no:cacheprovider"]),
        ("pytest -k fast", ["-m", "pytest", "-q", "-p", "no:cacheprovider", "-k", "fast"]),
        ("python report.py data.csv", ["report.py", "data.csv"]),
    ],
)
def test_command_for_uses_the_current_interpreter(step, expected_tail):
    command = command_for(step)
    assert command[0] == my_executions.sys.executable
    assert command[1:] == expected_tail


def test_command_for_leaves_shell_steps_to_the_shell():
    assert command_for("docker compose run --rm tests") is None


def test_run_step_passes_and_fails_with_pytest(tmp_path):
    (tmp_path / "test_ok.py").write_text(PASSING_TEST)
    assert run_step({"run": "pytest"}, tmp_path)[0]
    (tmp_path / "test_ko.py").write_text(FAILING_TEST)
    ok, output = run_step({"run": "pytest"}, tmp_path)
    assert not ok
    assert "test_ko" in output


def test_run_step_compares_stdout_with_the_expected_file(tmp_path):
    (tmp_path / "script.py").write_text('print("total: 42")\n')
    (tmp_path / "output.txt").write_text("total: 42\n")
    assert run_step({"run": "python script.py", "expect": "output.txt"}, tmp_path)[0]
    (tmp_path / "output.txt").write_text("total: 41\n")
    ok, output = run_step({"run": "python script.py", "expect": "output.txt"}, tmp_path)
    assert not ok
    assert "differs from output.txt" in output


def test_run_step_runs_shell_steps(tmp_path):
    assert run_step({"run": "test -d ."}, tmp_path)[0]
    assert not run_step({"run": "exit 3"}, tmp_path)[0]


def test_run_step_writes_no_bytecode(tmp_path):
    (tmp_path / "helper.py").write_text("VALUE = 1\n")
    (tmp_path / "test_helper.py").write_text("from helper import VALUE\n\ndef test_value():\n    assert VALUE == 1\n")
    assert run_step({"run": "pytest"}, tmp_path)[0]
    assert not (tmp_path / "__pycache__").exists()
    assert not (tmp_path / ".pytest_cache").exists()


def test_run_filters_by_id_and_runtime_and_reports_failures(tmp_path, capsys):
    make_exercise(tmp_path, "demo/01-ok", {"test_a.py": PASSING_TEST})
    make_exercise(tmp_path, "demo/02-ko", {"test_a.py": FAILING_TEST})
    assert run("01-ok", ["fr", "en"], "all", tmp_path) == 0
    assert "2 passed, 0 failed" in capsys.readouterr().out
    assert run("demo", ["fr"], "all", tmp_path) == 1
    out = capsys.readouterr().out
    assert "FAIL demo/02-ko [fr] pytest" in out
    assert run("demo", ["fr"], "docker", tmp_path) == 0
    assert "0 passed, 0 failed, 0 skipped" in capsys.readouterr().out


def test_run_skips_docker_exercises_without_docker(tmp_path, monkeypatch, capsys):
    make_exercise(tmp_path, "demo/01-db", {"test_a.py": PASSING_TEST}, runtime="docker", extra='requires = "Postgres"')
    monkeypatch.setattr(my_executions.shutil, "which", lambda name: None)
    assert run("", ["fr"], "all", tmp_path) == 0
    out = capsys.readouterr().out
    assert "1 skipped" in out
    assert "SKIP demo/01-db" in out


def test_cli_lists_and_writes_the_catalog(tmp_path, monkeypatch, capsys):
    exercises = tmp_path / "exercises"
    make_exercise(exercises, "demo/01-a", {"test_a.py": PASSING_TEST})
    monkeypatch.setattr(my_executions, "EXERCISES_DIR", exercises)
    main(["list"])
    assert "demo/01-a" in capsys.readouterr().out
    target = tmp_path / "catalog.json"
    main(["catalog", str(target)])
    assert json.loads(target.read_text())["exercises"][0]["id"] == "demo/01-a"


def test_cli_run_exits_with_the_result(tmp_path, monkeypatch):
    exercises = tmp_path / "exercises"
    make_exercise(exercises, "demo/01-ko", {"test_a.py": FAILING_TEST})
    monkeypatch.setattr(my_executions, "EXERCISES_DIR", exercises)
    with pytest.raises(SystemExit) as stop:
        main(["run", "demo", "--lang", "en"])
    assert stop.value.code == 1
