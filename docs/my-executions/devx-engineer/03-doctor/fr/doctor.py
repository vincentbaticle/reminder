"""Check that the workstation is ready to work on orders-service."""

import os
import shutil
import socket
import subprocess
import sys
from collections.abc import Callable
from dataclasses import dataclass

MIN_PYTHON = (3, 12)
REQUIRED_COMMANDS = ("docker", "uv", "git")
REQUIRED_ENV = ("DATABASE_URL",)
API_PORT = 8000
DOCKER_TIMEOUT_SECONDS = 10


# Bien : chaque résultat porte sa correction, affichée en cas d'échec
@dataclass(frozen=True)
class CheckResult:
    """Outcome of one workstation check, with a fix to show on failure."""

    name: str
    ok: bool
    fix: str = ""


# Bien : une vérification par fonction, indépendante des autres
def check_python_version() -> CheckResult:
    """Check that the running Python is recent enough."""
    current = sys.version_info[:2]
    return CheckResult(
        name=f"Python >= {MIN_PYTHON[0]}.{MIN_PYTHON[1]}",
        ok=current >= MIN_PYTHON,
        fix="lancer `mise install` à la racine du dépôt",
    )


# Bien : une commande absente du PATH donne une correction, pas une trace
def check_command(command: str) -> CheckResult:
    """Check that a command is available in the PATH."""
    return CheckResult(
        name=f"commande `{command}`",
        ok=shutil.which(command) is not None,
        fix=f"lancer `mise install`, ou installer {command}",
    )


# Bien : un délai maximal, pour ne pas bloquer si Docker ne répond plus
def check_docker_running() -> CheckResult:
    """Check that the Docker daemon answers."""
    name = "Docker démarré"
    if shutil.which("docker") is None:
        return CheckResult(name, False, "installer Docker, puis le démarrer")
    try:
        result = subprocess.run(
            ["docker", "info"],
            capture_output=True,
            timeout=DOCKER_TIMEOUT_SECONDS,
            check=False,
        )
    except subprocess.TimeoutExpired:
        return CheckResult(name, False, "Docker ne répond pas : le redémarrer")
    return CheckResult(name, result.returncode == 0, "démarrer Docker")


# Bien : une variable vide compte comme absente
def check_env_var(variable: str) -> CheckResult:
    """Check that an environment variable is set and not empty."""
    return CheckResult(
        name=f"variable {variable}",
        ok=bool(os.environ.get(variable)),
        fix="lancer la commande depuis le dépôt pour que mise charge [env]",
    )


# Bien : la correction donne la commande qui trouve le processus fautif
def check_port_free(port: int) -> CheckResult:
    """Check that nothing already listens on a local port."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        busy = sock.connect_ex(("127.0.0.1", port)) == 0
    return CheckResult(
        name=f"port {port} libre",
        ok=not busy,
        fix=f"trouver le processus avec `lsof -i :{port}` et l'arrêter",
    )


# Bien : la liste des vérifications est remplaçable dans les tests
def all_checks() -> list[Callable[[], CheckResult]]:
    """List every check to run, in display order."""
    checks: list[Callable[[], CheckResult]] = [check_python_version]
    checks += [lambda c=c: check_command(c) for c in REQUIRED_COMMANDS]
    checks.append(check_docker_running)
    checks += [lambda v=v: check_env_var(v) for v in REQUIRED_ENV]
    checks.append(lambda: check_port_free(API_PORT))
    return checks


# Bien : tout s'affiche d'un coup, et le code de sortie sert à la CI
def main() -> int:
    """Run all checks, print a report and return the exit code."""
    results = [check() for check in all_checks()]
    for result in results:
        status = "OK " if result.ok else "KO "
        print(f"[{status}] {result.name}")
        if not result.ok:
            print(f"       correction : {result.fix}")
    failures = [r for r in results if not r.ok]
    print(f"\n{len(results) - len(failures)}/{len(results)} vérifications OK")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
