"""Catalog and local runner for the exercises of docs/my-executions.

Each exercise lives in docs/my-executions/<role>/<NN-slug>/ with an exercise.toml
manifest and one folder per page language (fr/, en/) holding the code and its tests.

PYODIDE_PACKAGES lists the Pyodide packages an exercise may load in the browser, with their
version in that Pyodide release (None: part of the Python build, nothing to pin locally).

Usage:
    python tools/my_executions.py list
    python tools/my_executions.py run [FILTER] [--lang fr|en|all] [--runtime browser|docker|all]
    python tools/my_executions.py catalog OUTPUT.json
"""

import argparse
import json
import os
import shlex
import shutil
import subprocess
import sys
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXERCISES_DIR = ROOT / "docs" / "my-executions"
PYODIDE_VERSION = "0.27.7"
PYODIDE_PACKAGES = {
    "pytest": "8.1.1",
    "pydantic": "2.10.5",
    "duckdb": "1.1.2",
    "pandas": "2.2.3",
    "numpy": "2.0.2",
    "pyyaml": "6.0.2",
    "sqlite3": None,
}
RUNTIMES = ("browser", "docker")
LANGS = ("fr", "en")
IGNORED_NAMES = {"__pycache__", ".pytest_cache", ".ruff_cache", ".hypothesis", ".import_linter_cache", "node_modules"}
STEP_TIMEOUT_SECONDS = 600


@dataclass
class Exercise:
    """One runnable exercise, read from its exercise.toml manifest."""

    id: str
    path: Path
    title: dict
    page: str
    anchor: dict
    runtime: str
    packages: list = field(default_factory=list)
    pip: list = field(default_factory=list)
    steps: list = field(default_factory=list)
    requires: str = ""

    def files(self, lang: str) -> list[str]:
        """Relative paths of the files of one language folder, sorted."""
        folder = self.path / lang
        return sorted(
            str(p.relative_to(folder))
            for p in folder.rglob("*")
            if p.is_file() and not IGNORED_NAMES & set(p.relative_to(folder).parts)
        )

    def to_json(self) -> dict:
        """Entry of the catalog read by the browser runner."""
        return {
            "id": self.id,
            "role": self.id.split("/")[0],
            "title": self.title,
            "page": self.page,
            "anchor": self.anchor,
            "runtime": self.runtime,
            "requires": self.requires,
            "packages": self.packages,
            "pip": self.pip,
            "steps": self.steps,
            "files": {lang: self.files(lang) for lang in LANGS},
        }


def load_exercises(root: Path | None = None) -> list[Exercise]:
    """All exercises under root (default: docs/my-executions), sorted by role then number."""
    exercises = []
    for manifest in sorted((root or EXERCISES_DIR).glob("*/*/exercise.toml")):
        data = tomllib.loads(manifest.read_text(encoding="utf-8"))
        folder = manifest.parent
        exercises.append(
            Exercise(
                id=f"{folder.parent.name}/{folder.name}",
                path=folder,
                title=data["title"],
                page=data["page"],
                anchor=data["anchor"],
                runtime=data["runtime"],
                packages=data.get("packages", []),
                pip=data.get("pip", []),
                steps=data.get("steps", []),
                requires=data.get("requires", ""),
            )
        )
    return exercises


def catalog(root: Path | None = None) -> dict:
    """The whole catalog as a JSON-ready dict."""
    return {"pyodide": PYODIDE_VERSION, "exercises": [e.to_json() for e in load_exercises(root)]}


def command_for(step: str) -> list[str] | None:
    """Translate a manifest step into a local command, None for a shell step."""
    parts = shlex.split(step)
    if parts[0] == "pytest":
        return [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", *parts[1:]]
    if parts[0] == "python":
        return [sys.executable, *parts[1:]]
    return None


def run_step(step: dict, cwd: Path) -> tuple[bool, str]:
    """Run one step in its folder, compare stdout to the expected file when there is one."""
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
    command = command_for(step["run"])
    result = subprocess.run(
        command if command else step["run"],
        shell=command is None,
        cwd=cwd,
        env=env,
        capture_output=True,
        text=True,
        timeout=STEP_TIMEOUT_SECONDS,
    )
    output = result.stdout + result.stderr
    if result.returncode != 0:
        return False, output
    if "expect" in step:
        expected = (cwd / step["expect"]).read_text(encoding="utf-8").strip()
        if result.stdout.strip() != expected:
            return False, f"stdout differs from {step['expect']}:\n{result.stdout}"
    return True, output


def run(filter_text: str, langs: list[str], runtime: str, root: Path | None = None) -> int:
    """Run the selected exercises and print a summary; exit code 1 if one fails."""
    docker_ok = shutil.which("docker") is not None
    failures, skipped, passed = [], [], 0
    for exercise in load_exercises(root):
        if filter_text not in exercise.id or runtime not in ("all", exercise.runtime):
            continue
        if exercise.runtime == "docker" and not docker_ok:
            skipped.append(f"{exercise.id} (Docker introuvable / Docker not found)")
            continue
        for lang in langs:
            for step in exercise.steps:
                ok, output = run_step(step, exercise.path / lang)
                label = f"{exercise.id} [{lang}] {step['run']}"
                print(("PASS " if ok else "FAIL ") + label)
                if ok:
                    passed += 1
                else:
                    failures.append(label)
                    print(output)
    print(f"\n{passed} passed, {len(failures)} failed, {len(skipped)} skipped")
    for item in skipped:
        print(f"SKIP {item}")
    return 1 if failures else 0


def main(argv: list[str] | None = None) -> None:
    """Command line entry point."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("list")
    run_parser = sub.add_parser("run")
    run_parser.add_argument("filter", nargs="?", default="")
    run_parser.add_argument("--lang", choices=[*LANGS, "all"], default="all")
    run_parser.add_argument("--runtime", choices=[*RUNTIMES, "all"], default="all")
    catalog_parser = sub.add_parser("catalog")
    catalog_parser.add_argument("output", type=Path)
    args = parser.parse_args(argv)

    if args.command == "list":
        for exercise in load_exercises():
            print(f"{exercise.runtime:8} {exercise.id:45} {exercise.title['fr']}")
    elif args.command == "catalog":
        args.output.write_text(json.dumps(catalog(), ensure_ascii=False, indent=1), encoding="utf-8")
    else:
        langs = list(LANGS) if args.lang == "all" else [args.lang]
        sys.exit(run(args.filter, langs, args.runtime))


if __name__ == "__main__":
    main()
