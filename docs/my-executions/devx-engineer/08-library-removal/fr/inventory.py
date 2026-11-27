"""Inventory the usages of legacy_config across many cloned repositories."""

import ast
import sys
from collections import Counter
from pathlib import Path

TARGET = "legacy_config"


# Bien : suit les alias d'import et les imports nommés, pas le texte
def used_functions(source: str) -> Counter[str]:
    """Count the legacy_config functions used in one Python source file."""
    tree = ast.parse(source)
    aliases: set[str] = set()
    usages: Counter[str] = Counter()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            aliases |= {a.asname or a.name for a in node.names if a.name == TARGET}
        elif isinstance(node, ast.ImportFrom) and node.module == TARGET:
            usages.update(a.name for a in node.names)
    for node in ast.walk(tree):
        if (
            isinstance(node, ast.Attribute)
            and isinstance(node.value, ast.Name)
            and node.value.id in aliases
        ):
            usages[node.attr] += 1
    return usages


# Bien : un fichier illisible est signalé et ignoré, l'inventaire continue
def inventory(repos_root: Path) -> dict[str, Counter[str]]:
    """Return the functions used per repository, for repositories that use the library."""
    result: dict[str, Counter[str]] = {}
    for repo in sorted(p for p in repos_root.iterdir() if p.is_dir()):
        total: Counter[str] = Counter()
        for path in repo.rglob("*.py"):
            if ".venv" in path.parts:
                continue
            try:
                total += used_functions(path.read_text(encoding="utf-8"))
            except (SyntaxError, UnicodeDecodeError) as error:
                print(f"ignoré {path}: {error}", file=sys.stderr)
        if total:
            result[repo.name] = total
    return result


if __name__ == "__main__":
    usages = inventory(Path(sys.argv[1]))
    overall: Counter[str] = sum(usages.values(), Counter())
    print(f"{len(usages)} dépôts utilisent {TARGET}")
    for function, count in overall.most_common():
        print(f"  {function:<20} {count} usages")
