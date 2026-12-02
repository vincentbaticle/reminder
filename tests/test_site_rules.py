"""Regression tests on the rules of CLAUDE.md that a script can check across the whole site."""

import json
import re
from pathlib import Path

import pytest

BANNED = {chr(0x2014): "em dash", chr(0x2013): "en dash", **{chr(c): "arrow" for c in range(0x2190, 0x2194)}}
TEXT_SUFFIXES = {".md", ".py", ".js", ".css", ".toml", ".yml", ".yaml", ".sql", ".txt", ".ts", ".php", ".tf", ".json"}
SINGLE_LANGUAGE_PAGES = {"knowledge/expressions.md"}
DISCLAIMER = {"fr": '!!! warning "Avertissement"', "en": '!!! warning "Disclaimer"'}


def french_pages(docs: Path) -> list[Path]:
    """Every French page of the site."""
    return sorted(p for p in docs.rglob("*.md") if not p.name.endswith(".en.md"))


def all_pages(docs: Path) -> list[Path]:
    """Every page of the site, both languages."""
    return sorted(docs.rglob("*.md"))


def load_terms(docs: Path) -> dict:
    """The hover definitions of terms-data.js."""
    source = (docs / "javascripts" / "terms-data.js").read_text(encoding="utf-8")
    return json.loads(source[source.index("{"): source.rindex("}") + 1])


def written_files(root: Path):
    """Every text file committed by hand: pages, exercises, tools, tests, README, CLAUDE.md."""
    for folder in ("docs", "tools", "tests"):
        for path in (root / folder).rglob("*"):
            if path.is_file() and path.suffix in TEXT_SUFFIXES and path.name != "terms-data.js":
                yield path
    yield root / "README.md"
    yield root / "CLAUDE.md"


def test_no_em_dash_en_dash_or_arrow(root):
    offenders = []
    for path in written_files(root):
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            for char, name in BANNED.items():
                if char in line:
                    offenders.append(f"{path.relative_to(root)}:{number} {name}")
    assert not offenders


def test_every_french_page_has_its_english_twin(docs):
    missing = [
        str(p.relative_to(docs)) for p in french_pages(docs)
        if str(p.relative_to(docs)) not in SINGLE_LANGUAGE_PAGES and not p.with_name(p.stem + ".en.md").exists()
    ]
    assert not missing


@pytest.mark.parametrize("lang", ["fr", "en"])
def test_every_page_starts_with_the_disclaimer(docs, lang):
    pages = [p for p in all_pages(docs) if p.name.endswith(".en.md") == (lang == "en")]
    missing = []
    for page in pages:
        text = re.sub(r"\A---\n.*?\n---\n", "", page.read_text(encoding="utf-8"), flags=re.S)
        lines = [line for line in text.splitlines() if line.strip() and not line.startswith("<")]
        if len(lines) < 2 or not lines[0].startswith("# ") or lines[1] != DISCLAIMER[lang]:
            missing.append(str(page.relative_to(docs)))
    assert not missing


def test_every_hover_term_is_defined_in_both_languages(docs):
    terms = load_terms(docs)
    used = set()
    for page in all_pages(docs):
        used |= set(re.findall(r'data-term="([^"]+)"', page.read_text(encoding="utf-8")))
    assert not used - set(terms["fr"]), "missing in REMINDER_TERMS.fr"
    assert not used - set(terms["en"]), "missing in REMINDER_TERMS.en"


def test_every_term_definition_is_complete(docs):
    terms = load_terms(docs)
    assert set(terms["fr"]) == set(terms["en"])
    incomplete = [
        f"{lang}:{key}" for lang in ("fr", "en") for key, value in terms[lang].items()
        if not value.get("term") or not value.get("definition") or not value.get("example")
        or not isinstance(value.get("example_is_code"), bool)
    ]
    assert not incomplete


def test_every_nav_entry_exists(root, docs):
    nav = re.findall(r":\s+([\w/.-]+\.md)\s*$", (root / "mkdocs.yml").read_text(encoding="utf-8"), re.M)
    assert nav
    assert [p for p in nav if not (docs / p).is_file()] == []


def test_every_page_is_in_the_nav(root, docs):
    nav = set(re.findall(r":\s+([\w/.-]+\.md)\s*$", (root / "mkdocs.yml").read_text(encoding="utf-8"), re.M))
    orphans = [str(p.relative_to(docs)) for p in french_pages(docs) if str(p.relative_to(docs)) not in nav]
    assert not orphans


def test_every_code_block_declares_its_kind(docs):
    untyped = []
    for page in all_pages(docs):
        fence = None
        for number, line in enumerate(page.read_text(encoding="utf-8").splitlines(), 1):
            stripped = line.strip()
            match = re.match(r"^(`{3,})(.*)$", stripped)
            if not match:
                continue
            ticks, info = match.groups()
            if fence is None:
                fence = ticks
                if info.strip() != "mermaid" and not re.search(r"\.ex-(bad|good|ref|illus|compare)\b", info):
                    untyped.append(f"{page.relative_to(docs)}:{number}")
            elif ticks == fence and not info.strip():
                fence = None
    assert not untyped


ORAL_ANSWER_ROLES = ["workplace-engineer", "ai-engineer", "data-analyst", "devx-engineer", "product-manager", "qa-engineer", "software-architect", "software-engineer", "staff-engineer"]
ORAL_ANSWER_MARKERS = {
    "fr": ("**En clair.**", "**La phrase à éviter** :", "**Ma réponse en 30 secondes** :", "> « "),
    "en": ("**In plain words.**", "**The answer to avoid**:", "**My 30-second answer**:", '> "'),
}


@pytest.mark.parametrize("lang", ["fr", "en"])
@pytest.mark.parametrize("role", ORAL_ANSWER_ROLES)
def test_every_interview_question_has_plain_words_trap_and_oral_answer(docs, role, lang):
    suffix = ".en.md" if lang == "en" else ".md"
    text = (docs / "entretiens" / role / f"questions{suffix}").read_text(encoding="utf-8")
    sections = re.split(r"^### ", text, flags=re.M)[1:]
    missing = [
        section.splitlines()[0] for section in sections
        if not all(marker in section.split("\n## ")[0] for marker in ORAL_ANSWER_MARKERS[lang])
    ]
    assert sections and not missing


EXAMPLE_ROLES = ["workplace-engineer"]
EXAMPLE_LABEL = {"fr": "**Exemple concret.**", "en": "**Concrete example.**"}


@pytest.mark.parametrize("lang", ["fr", "en"])
@pytest.mark.parametrize("role", EXAMPLE_ROLES)
def test_every_interview_question_has_a_concrete_example(docs, role, lang):
    suffix = ".en.md" if lang == "en" else ".md"
    text = (docs / "entretiens" / role / f"questions{suffix}").read_text(encoding="utf-8")
    sections = re.split(r"^### ", text, flags=re.M)[1:]
    missing = [s.splitlines()[0] for s in sections if EXAMPLE_LABEL[lang] not in s.split("\n## ")[0]]
    assert sections and not missing
