"""Anonymous, opt-out usage telemetry for the devx internal CLI."""

import functools
import json
import logging
import os
import platform
import time
import urllib.request
from collections.abc import Callable
from typing import Any

TELEMETRY_URL = "https://telemetry.example.com/v1/events"
TELEMETRY_TIMEOUT_SECONDS = 0.5
OPT_OUT_VARIABLE = "DEVX_TELEMETRY"
CLI_VERSION = "1.8.0"

logger = logging.getLogger(__name__)


# Bien : un opt-out par variable d'environnement, documenté
def telemetry_enabled() -> bool:
    """Return False when the developer opted out with DEVX_TELEMETRY=0."""
    return os.environ.get(OPT_OUT_VARIABLE, "1") != "0"


# Bien : un envoi borné dans le temps, qui ne lève jamais d'erreur
def send_event(event: dict[str, Any]) -> None:
    """Send one event, never raising and never waiting more than the timeout."""
    request = urllib.request.Request(
        TELEMETRY_URL,
        data=json.dumps(event).encode(),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        urllib.request.urlopen(request, timeout=TELEMETRY_TIMEOUT_SECONDS).close()
    except OSError as error:
        logger.debug("telemetry not sent: %s", error)


# Bien : seuls la commande, la durée, le code de sortie, la version, le système et l'équipe partent
def tracked(command_name: str, team: str) -> Callable:
    """Decorate a CLI command to report its duration and exit code."""

    def decorator(func: Callable[..., int]) -> Callable[..., int]:
        """Wrap the command function."""

        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> int:
            """Run the command, then report it if telemetry is enabled."""
            start = time.monotonic()
            exit_code = 1
            try:
                exit_code = func(*args, **kwargs)
                return exit_code
            finally:
                if telemetry_enabled():
                    send_event({
                        "command": command_name,
                        "exit_code": exit_code,
                        "duration_ms": round((time.monotonic() - start) * 1000),
                        "cli_version": CLI_VERSION,
                        "os": platform.system(),
                        "team": team,
                    })

        return wrapper

    return decorator
