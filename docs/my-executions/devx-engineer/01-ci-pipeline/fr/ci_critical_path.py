"""Estimate the critical path of a GitLab CI pipeline from its stages, needs and job durations."""

from fnmatch import fnmatch
from pathlib import Path

import yaml

RESERVED_KEYS = {"stages", "default", "variables", "include", "workflow"}


# Exemple : les jobs du fichier, sans les mots-clés globaux ni les modèles cachés comme .python
def load_pipeline(path: Path) -> tuple[list[str], dict[str, dict]]:
    """Return the stages and the jobs of a .gitlab-ci.yml file."""
    config = yaml.safe_load(path.read_text(encoding="utf-8"))
    jobs = {
        name: job for name, job in config.items()
        if name not in RESERVED_KEYS and not name.startswith(".")
    }
    return config["stages"], jobs


# Exemple : un job sans needs attend la fin des stages précédents, needs: [] le fait démarrer tout de suite
def critical_path(path: Path, minutes: dict[str, float]) -> float:
    """Return the pipeline duration in minutes, given an estimated duration per job."""
    stages, jobs = load_pipeline(path)
    finish: dict[str, float] = {}
    for index, stage in enumerate(stages):
        earlier = [name for name, job in jobs.items() if stages.index(job["stage"]) < index]
        for name, job in jobs.items():
            if job["stage"] != stage:
                continue
            waits_for = job["needs"] if "needs" in job else earlier
            start = max((finish[other] for other in waits_for), default=0.0)
            finish[name] = start + minutes[name]
    return max(finish.values())


# Exemple : approche les règles changes de GitLab, où **/ peut aussi ne valoir aucun dossier
def runs_for_changes(job: dict, changed_files: list[str]) -> bool:
    """Tell whether a job with rules: changes runs for a merge request touching these files."""
    patterns = [pattern for rule in job.get("rules", []) for pattern in rule.get("changes", [])]
    if not patterns:
        return True
    return any(
        fnmatch(path, pattern) or fnmatch(path, pattern.replace("**/", ""))
        for path in changed_files
        for pattern in patterns
    )
