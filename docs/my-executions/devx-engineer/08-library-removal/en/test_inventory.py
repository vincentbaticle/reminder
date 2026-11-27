"""Tests for the legacy_config inventory."""

from collections import Counter
from pathlib import Path

from inventory import inventory, used_functions


# Good : an aliased import is followed to its calls
def test_aliased_import_is_followed():
    """cfg.load() counts as a usage of legacy_config.load."""
    source = "import legacy_config as cfg\ncfg.load('a')\ncfg.load('b')\n"

    assert used_functions(source) == Counter({"load": 2})


# Good : a named import counts each imported function
def test_named_import_counts_each_function():
    """from legacy_config import load, reload counts both names."""
    assert used_functions("from legacy_config import load, reload\n") == Counter({"load": 1, "reload": 1})


# Good : comments and strings do not count, where a grep would count them
def test_comments_and_strings_are_not_usages():
    """The name in a comment or a string is not a usage."""
    source = "# legacy_config.load is old\nNOTE = 'legacy_config.reload'\n"

    assert used_functions(source) == Counter()


# Good : another module that also has a load function does not count
def test_other_module_with_same_function_name_is_ignored():
    """json.load is not legacy_config.load."""
    assert used_functions("import json\njson.load(open('a.json'))\n") == Counter()


# Example : creates a Python file in a fake repository
def write(path: Path, source: str) -> None:
    """Write a source file, creating its folders."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(source, encoding="utf-8")


# Good : the venv, unreadable files and repositories without usage are left out
def test_inventory_skips_venv_broken_files_and_unused_repos(tmp_path, capsys):
    """Only real usages in readable files are counted, per repository."""
    write(tmp_path / "orders-service" / "app.py", "import legacy_config\nlegacy_config.get_secret('k')\n")
    write(tmp_path / "orders-service" / ".venv" / "lib" / "dep.py", "import legacy_config\nlegacy_config.load()\n")
    write(tmp_path / "orders-service" / "broken.py", "def oops(:\n")
    write(tmp_path / "web-app" / "main.py", "print('no legacy here')\n")

    result = inventory(tmp_path)

    assert result == {"orders-service": Counter({"get_secret": 1})}
    assert "skipped" in capsys.readouterr().err
