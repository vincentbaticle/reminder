"""Unit tests of tools/mkdocs_hook.py: the catalog and the exercise files land in the built site."""

import json

import mkdocs_hook
import my_executions


def test_post_build_writes_the_catalog_and_copies_every_file(tmp_path, monkeypatch):
    exercises = tmp_path / "docs" / "my-executions"
    lang = exercises / "demo" / "01-ci" / "fr"
    lang.mkdir(parents=True)
    (lang / ".gitlab-ci.yml").write_text("stages: [test]\n")
    (lang / "test_ci.py").write_text("def test_ok():\n    pass\n")
    (lang / "__pycache__").mkdir()
    (lang / "__pycache__" / "test_ci.cpython-312.pyc").write_bytes(b"0")
    (lang.parent / "en").mkdir()
    (lang.parent / "exercise.toml").write_text(
        'title.fr = "t"\ntitle.en = "t"\npage = "p"\nanchor.fr = "a"\nanchor.en = "a"\nruntime = "browser"\n'
    )
    monkeypatch.setattr(mkdocs_hook, "EXERCISES_DIR", exercises)
    monkeypatch.setattr(my_executions, "EXERCISES_DIR", exercises)
    site = tmp_path / "site"

    mkdocs_hook.on_post_build({"site_dir": str(site)})

    built = site / "my-executions"
    assert json.loads((built / "catalog.json").read_text())["exercises"][0]["id"] == "demo/01-ci"
    assert (built / "demo" / "01-ci" / "fr" / ".gitlab-ci.yml").exists()
    assert (built / "demo" / "01-ci" / "fr" / "test_ci.py").exists()
    assert not (built / "demo" / "01-ci" / "fr" / "__pycache__").exists()


def test_post_build_can_run_twice_on_the_same_site(tmp_path, monkeypatch):
    exercises = tmp_path / "my-executions"
    (exercises / "demo" / "01-a" / "fr").mkdir(parents=True)
    (exercises / "demo" / "01-a" / "fr" / "a.py").write_text("A = 1\n")
    monkeypatch.setattr(mkdocs_hook, "EXERCISES_DIR", exercises)
    monkeypatch.setattr(my_executions, "EXERCISES_DIR", exercises)
    config = {"site_dir": str(tmp_path / "site")}
    mkdocs_hook.on_post_build(config)
    mkdocs_hook.on_post_build(config)
    assert (tmp_path / "site" / "my-executions" / "demo" / "01-a" / "fr" / "a.py").read_text() == "A = 1\n"
