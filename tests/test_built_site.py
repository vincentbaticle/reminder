"""Regression tests on the built site (site/), run after `mkdocs build`: links and the exercise catalog."""

import json
import re
from pathlib import Path
from urllib.parse import unquote, urlparse

import pytest
from my_executions import LANGS, load_exercises

HREF = re.compile(r'(?:href|src)="([^"]+)"')


@pytest.fixture(scope="module")
def site(root: Path) -> Path:
    """The built site, or a skip when it has not been built."""
    path = root / "site"
    if not (path / "index.html").exists():
        pytest.skip("site/ not built: run mise run build first")
    return path


def local_targets(page: Path, site: Path):
    """Each local link of a built page, resolved to a path inside the site."""
    for link in HREF.findall(page.read_text(encoding="utf-8")):
        parsed = urlparse(link)
        if parsed.scheme or parsed.netloc or link.startswith(("#", "mailto:", "javascript:", "data:")):
            continue
        target = (page.parent / unquote(parsed.path)).resolve()
        if site.resolve() in target.parents or target == site.resolve():
            yield link, target


def test_no_broken_local_link(site):
    broken = []
    for page in site.rglob("*.html"):
        for link, target in local_targets(page, site):
            if not (target.is_file() or (target / "index.html").is_file()):
                broken.append(f"{page.relative_to(site)}: {link}")
    assert not broken[:20], f"{len(broken)} broken links"


def test_catalog_lists_every_exercise_with_its_files(site):
    catalog = json.loads((site / "my-executions" / "catalog.json").read_text(encoding="utf-8"))
    assert [e["id"] for e in catalog["exercises"]] == [e.id for e in load_exercises()]
    for entry in catalog["exercises"]:
        for lang in LANGS:
            for name in entry["files"][lang]:
                assert (site / "my-executions" / entry["id"] / lang / name).is_file(), f"{entry['id']} {lang} {name}"


def test_catalog_anchors_exist_in_the_built_pages(site):
    catalog = json.loads((site / "my-executions" / "catalog.json").read_text(encoding="utf-8"))
    for entry in catalog["exercises"]:
        for lang in LANGS:
            prefix = site / "en" if lang == "en" else site
            html = (prefix / entry["page"] / "index.html").read_text(encoding="utf-8")
            assert f'id="{entry["anchor"][lang]}"' in html, f"{entry['id']} {lang}"


def test_run_boxes_and_runner_script_are_in_the_pages(site):
    for page in (site / "entretiens").glob("*/exercices/index.html"):
        html = page.read_text(encoding="utf-8")
        if 'class="exec-run"' in html:
            assert "javascripts/executions.js" in html, page
