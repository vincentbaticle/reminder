"""Regression tests on the real exercises: manifests, pages, includes, browser limits and Docker stacks."""

import re
import tomllib
import unicodedata
from pathlib import Path

import pytest
from my_executions import EXERCISES_DIR, IGNORED_NAMES, LANGS, PYODIDE_PACKAGES, RUNTIMES, load_exercises

EXERCISES = load_exercises()
BROWSER = [e for e in EXERCISES if e.runtime == "browser"]
DOCKER = [e for e in EXERCISES if e.runtime == "docker"]
SNIPPET = re.compile(r'^\s*--8<-- "([^"]+)"', re.M)
MARKER = re.compile(r'<div class="exec-run" data-exercise="([^"]+)"></div>')
NOT_IN_PYODIDE = re.compile(r"^\s*(import|from)\s+(requests|httpx|psycopg|defusedxml|hypothesis)\b", re.M)


def ids(exercises):
    """Readable test ids."""
    return [e.id for e in exercises]


def slugify(heading: str) -> str:
    """Same slug as python-markdown's toc extension, used for the page anchors."""
    text = unicodedata.normalize("NFKD", heading).encode("ascii", "ignore").decode("ascii")
    text = re.sub(r"[^\w\s-]", "", text).strip().lower()
    return re.sub(r"[-\s]+", "-", text)


def page_file(docs: Path, page: str, lang: str) -> Path:
    """The Markdown source of a page in one language."""
    return docs / (f"{page}.md" if lang == "fr" else f"{page}.en.md")


def test_there_are_exercises():
    assert len(EXERCISES) >= 60
    assert len(BROWSER) >= 40


@pytest.mark.parametrize("exercise", EXERCISES, ids=ids(EXERCISES))
def test_manifest_is_complete(exercise):
    assert set(exercise.title) == set(LANGS)
    assert set(exercise.anchor) == set(LANGS)
    assert exercise.runtime in RUNTIMES
    assert exercise.steps, "an exercise without steps proves nothing"
    assert re.fullmatch(r"[a-z-]+/\d{2}-[a-z0-9-]+", exercise.id)


@pytest.mark.parametrize("exercise", EXERCISES, ids=ids(EXERCISES))
def test_both_languages_hold_the_same_files(exercise):
    assert exercise.files("fr") == exercise.files("en")
    assert exercise.files("fr"), "empty exercise folder"


@pytest.mark.parametrize("exercise", EXERCISES, ids=ids(EXERCISES))
def test_anchor_matches_a_heading_of_the_page(exercise, docs):
    for lang in LANGS:
        source = page_file(docs, exercise.page, lang).read_text(encoding="utf-8")
        slugs = {slugify(h) for h in re.findall(r"^#{2,6} (.+)$", source, re.M)}
        assert exercise.anchor[lang] in slugs, f"{lang}: no heading gives #{exercise.anchor[lang]}"


@pytest.mark.parametrize("exercise", EXERCISES, ids=ids(EXERCISES))
def test_expected_outputs_exist(exercise):
    for step in exercise.steps:
        if "expect" in step:
            for lang in LANGS:
                assert (exercise.path / lang / step["expect"]).is_file()


@pytest.mark.parametrize("exercise", BROWSER, ids=ids(BROWSER))
def test_browser_exercise_stays_within_pyodide(exercise):
    assert set(exercise.packages) <= set(PYODIDE_PACKAGES), "package missing from Pyodide 0.27.7 or not pinned"
    for step in exercise.steps:
        assert step["run"].split()[0] in ("pytest", "python"), "the browser only runs pytest and python steps"
    for lang in LANGS:
        for path in (exercise.path / lang).rglob("*.py"):
            match = NOT_IN_PYODIDE.search(path.read_text(encoding="utf-8"))
            assert not match, f"{path.name}: '{match.group(0).strip()}' is not available in the browser"


@pytest.mark.parametrize("exercise", DOCKER, ids=ids(DOCKER))
def test_docker_exercise_says_what_it_needs(exercise):
    assert exercise.requires, "the page tells the reader what Docker brings, say it"
    assert any("docker" in step["run"] for step in exercise.steps)


def compose_files():
    """Every compose file of the exercises."""
    return sorted(EXERCISES_DIR.rglob("compose*.y*ml"))


def test_compose_projects_have_unique_names_and_create_no_network():
    names = []
    for path in compose_files():
        text = path.read_text(encoding="utf-8")
        match = re.search(r"^name:\s*(\S+)", text, re.M)
        assert match, f"{path}: a top-level name keeps fr/ and en/ stacks apart"
        names.append(match.group(1))
        assert not re.search(r"^networks:", text, re.M), f"{path}: no new Docker network"
    duplicates = {n for n in names if names.count(n) > 1}
    assert not duplicates


def test_compose_images_are_pinned():
    for path in compose_files():
        for image in re.findall(r"^\s*image:\s*(\S+)", path.read_text(encoding="utf-8"), re.M):
            tag = image.rsplit(":", 1)[-1] if ":" in image else ""
            assert tag and tag != "latest", f"{path}: {image} is not pinned"


def test_no_cache_or_build_leftovers():
    leftovers = [p for p in EXERCISES_DIR.rglob("*") if p.name in IGNORED_NAMES | {".terraform", "test-results"}]
    assert not leftovers


def exercise_pages(docs: Path):
    """Every exercise page, in both languages."""
    return sorted((docs / "entretiens").glob("*/exercices*.md"))


def test_every_include_points_to_an_existing_file_of_the_right_language(docs):
    for page in exercise_pages(docs):
        lang = "en" if page.name.endswith(".en.md") else "fr"
        for include in SNIPPET.findall(page.read_text(encoding="utf-8")):
            assert (EXERCISES_DIR / include).is_file(), f"{page}: {include}"
            assert f"/{lang}/" in include, f"{page}: {include} comes from the other language"


def test_markers_and_manifests_match(docs):
    known = {e.id for e in EXERCISES}
    for page in exercise_pages(docs):
        role = page.parent.name
        used = MARKER.findall(page.read_text(encoding="utf-8"))
        assert len(used) == len(set(used)), f"{page}: duplicated run box"
        assert set(used) == {i for i in known if i.startswith(f"{role}/")}, page


@pytest.mark.parametrize("exercise", EXERCISES, ids=ids(EXERCISES))
def test_page_shows_files_of_the_exercise(exercise, docs):
    for lang in LANGS:
        includes = SNIPPET.findall(page_file(docs, exercise.page, lang).read_text(encoding="utf-8"))
        assert any(i.startswith(f"{exercise.id}/{lang}/") for i in includes), "the page must show the tested code"


def test_local_pins_match_pyodide(root):
    pins = dict(
        line.split("==")
        for line in (root / "requirements-executions.txt").read_text().splitlines()
        if "==" in line and not line.startswith("#")
    )
    for package, version in PYODIDE_PACKAGES.items():
        if version:
            assert pins.get(package) == version, f"{package} must be pinned to Pyodide's {version}"


def test_manifests_parse_as_toml():
    for manifest in EXERCISES_DIR.glob("*/*/exercise.toml"):
        tomllib.loads(manifest.read_text(encoding="utf-8"))
