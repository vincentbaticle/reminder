"""End-to-end tests of docs/javascripts/executions.js: the built site is served and driven in Chromium.

Pyodide is downloaded from the jsDelivr CDN, so these tests need network access. They run in CI after the build
(`mise run test-e2e` locally).
"""

import functools
import http.server
import shutil
import threading
from pathlib import Path

import pytest
from my_executions import load_exercises

playwright_api = pytest.importorskip("playwright.sync_api")

FULL_RUN_TIMEOUT_MS = 15 * 60 * 1000
ONE_RUN_TIMEOUT_MS = 3 * 60 * 1000
BROWSER_COUNT = sum(e.runtime == "browser" for e in load_exercises())
DOCKER_COUNT = sum(e.runtime == "docker" for e in load_exercises())


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    """Static file handler that does not print every request."""

    def log_message(self, *args):
        """Keep the test output readable."""


def serve(folder: Path):
    """Serve a folder on a free local port in a background thread."""
    handler = functools.partial(QuietHandler, directory=str(folder))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


@pytest.fixture(scope="module")
def built_site(root: Path, tmp_path_factory) -> Path:
    """A copy of the built site, so a test can break an exercise without touching site/."""
    if not (root / "site" / "my-executions" / "catalog.json").exists():
        pytest.skip("site/ not built: run mise run build first")
    copy = tmp_path_factory.mktemp("site") / "site"
    shutil.copytree(root / "site", copy)
    return copy


@pytest.fixture(scope="module")
def base_url(built_site: Path):
    """URL of the served copy."""
    server = serve(built_site)
    yield f"http://127.0.0.1:{server.server_address[1]}"
    server.shutdown()


@pytest.fixture(scope="module")
def browser():
    """One headless Chromium for the module."""
    with playwright_api.sync_playwright() as playwright:
        chromium = playwright.chromium.launch()
        yield chromium
        chromium.close()


@pytest.fixture
def page(browser):
    """A fresh page per test."""
    context = browser.new_context()
    yield context.new_page()
    context.close()


@pytest.mark.parametrize(
    ("path", "passed", "summary"),
    [
        ("/my-executions/", "Réussi", f"{BROWSER_COUNT} réussis, 0 en échec, {DOCKER_COUNT} à lancer en local"),
        ("/en/my-executions/", "Passed", f"{BROWSER_COUNT} passed, 0 failed, {DOCKER_COUNT} to run locally"),
    ],
)
def test_run_everything_in_the_browser(page, base_url, path, passed, summary):
    page.goto(base_url + path)
    page.locator("#exec-catalog button").click()
    page.wait_for_function(
        f"document.querySelectorAll('.exec-table .exec-pass, .exec-table .exec-fail').length === {BROWSER_COUNT}",
        timeout=FULL_RUN_TIMEOUT_MS,
    )
    assert page.locator(".exec-summary").inner_text() == summary
    assert page.locator(".exec-table .exec-fail").count() == 0
    assert page.locator(".exec-table .exec-pass").count() == BROWSER_COUNT
    assert page.locator(".exec-table .exec-pass").first.inner_text() == passed


def test_catalog_links_open_the_exercise(page, base_url):
    page.goto(base_url + "/my-executions/")
    link = page.locator(".exec-table a").first
    href = link.get_attribute("href")
    page.goto(href)
    assert page.locator(f"#{href.split('#')[1]}").count() == 1


def test_one_box_runs_its_steps_and_shows_the_output(page, base_url):
    page.goto(base_url + "/entretiens/ai-engineer/exercices/")
    box = page.locator('.exec-run[data-exercise="ai-engineer/03-eval-stats"]')
    box.locator("button").click()
    status = box.locator(".exec-status")
    playwright_api.expect(status).to_have_text("Réussi", timeout=ONE_RUN_TIMEOUT_MS)
    output = box.locator(".exec-output").inner_text()
    assert "$ pytest" in output
    assert "$ python eval_stats.py" in output
    assert "pass^3=0.70" in output
    playwright_api.expect(box.locator("button")).to_have_text("Relancer")


def test_docker_box_tells_how_to_run_locally(page, base_url):
    docker = next(e for e in load_exercises() if e.runtime == "docker")
    page.goto(f"{base_url}/en/{docker.page}/")
    box = page.locator(f'.exec-run[data-exercise="{docker.id}"]')
    assert box.locator("button").count() == 0
    command = box.locator(".exec-command").inner_text()
    assert "git clone https://github.com/vincentbaticle/reminder.git" in command
    assert f"mise run executions -- {docker.id} --lang en" in command
    assert "Docker" in box.locator(".exec-note").inner_text()


def test_a_broken_exercise_is_reported_as_failed(page, base_url, built_site):
    test_file = built_site / "my-executions" / "ai-engineer" / "07-cost-model" / "fr" / "test_cost.py"
    test_file.write_text(test_file.read_text(encoding="utf-8") + "\n\ndef test_broken():\n    assert 1 == 2\n")
    page.goto(base_url + "/entretiens/ai-engineer/exercices/")
    box = page.locator('.exec-run[data-exercise="ai-engineer/07-cost-model"]')
    box.locator("button").click()
    playwright_api.expect(box.locator(".exec-status")).to_have_text("Échec", timeout=ONE_RUN_TIMEOUT_MS)
    assert "1 failed" in box.locator(".exec-output").inner_text()


def test_a_wrong_expected_output_is_reported_as_failed(page, base_url, built_site):
    expected = built_site / "my-executions" / "ai-engineer" / "04-rag-retrieval" / "en" / "output.txt"
    expected.write_text("something else\n", encoding="utf-8")
    page.goto(base_url + "/en/entretiens/ai-engineer/exercices/")
    box = page.locator('.exec-run[data-exercise="ai-engineer/04-rag-retrieval"]')
    box.locator("button").click()
    playwright_api.expect(box.locator(".exec-status")).to_have_text("Failed", timeout=ONE_RUN_TIMEOUT_MS)
    assert "does not match the expected file output.txt" in box.locator(".exec-output").inner_text()
