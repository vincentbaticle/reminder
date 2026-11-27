"""MkDocs hook: write the exercise catalog next to the exercise files of the built site."""

import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from my_executions import EXERCISES_DIR, IGNORED_NAMES, catalog  # noqa: E402


def on_post_build(config, **kwargs):
    """Write the catalog read by javascripts/executions.js, and copy every exercise file, dotfiles included
    (MkDocs skips files such as .gitlab-ci.yml, which the browser runner must fetch)."""
    target = Path(config["site_dir"]) / "my-executions" / "catalog.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(catalog(), ensure_ascii=False), encoding="utf-8")
    for role in (p for p in EXERCISES_DIR.iterdir() if p.is_dir()):
        shutil.copytree(
            role, target.parent / role.name, dirs_exist_ok=True, ignore=shutil.ignore_patterns(*IGNORED_NAMES)
        )
