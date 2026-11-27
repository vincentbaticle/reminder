"""Report which services lag behind the latest service template version."""

import sys
from pathlib import Path

import yaml
from packaging.version import InvalidVersion, Version

ANSWERS_FILE = ".copier-answers.yml"


# Bien : safe_load, et une version illisible devient None au lieu de planter
def template_version(repo: Path) -> Version | None:
    """Return the template version recorded in a repository, if any."""
    answers_path = repo / ANSWERS_FILE
    if not answers_path.exists():
        return None
    answers = yaml.safe_load(answers_path.read_text()) or {}
    try:
        return Version(str(answers.get("_commit", "")).lstrip("v"))
    except InvalidVersion:
        return None


# Bien : les dépôts sans version connue apparaissent aussi, avec -1
def drift_report(repos_root: Path, latest: Version) -> list[tuple[str, str, int]]:
    """List (repository, recorded version, major versions behind) rows."""
    rows = []
    for repo in sorted(p for p in repos_root.iterdir() if p.is_dir()):
        version = template_version(repo)
        if version is None:
            rows.append((repo.name, "inconnue", -1))
        elif version < latest:
            rows.append((repo.name, str(version), latest.major - version.major))
    return rows


# Bien : un retard inconnu est écrit en toutes lettres, pas en « -1 version de retard »
if __name__ == "__main__":
    root, latest_version = Path(sys.argv[1]), Version(sys.argv[2])
    for name, version, behind in drift_report(root, latest_version):
        lag = f"{behind} version(s) majeure(s) de retard" if behind >= 0 else "retard inconnu"
        print(f"{name:<30} {version:<10} {lag}")
