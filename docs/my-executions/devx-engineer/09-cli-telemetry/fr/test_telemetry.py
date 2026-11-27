"""Tests for the devx CLI usage telemetry."""

import urllib.error

import pytest
import telemetry


# Exemple : remplace l'envoi réseau par une liste, aucun test n'appelle le vrai serveur
@pytest.fixture
def sent(monkeypatch):
    """Capture the events instead of sending them."""
    events = []
    monkeypatch.setattr(telemetry, "send_event", events.append)
    monkeypatch.delenv(telemetry.OPT_OUT_VARIABLE, raising=False)
    return events


# Exemple : une commande de la CLI, qui reçoit un chemin à ne jamais envoyer
@telemetry.tracked("env-create", team="team-core")
def env_create(path: str) -> int:
    """Pretend to create an environment from a local path."""
    return 0


# Bien : seuls les six champs prévus partent, jamais les arguments de la commande
def test_event_holds_only_the_planned_fields(sent):
    """The event has the command, exit code, duration, version, OS and team, nothing else."""
    assert env_create("/home/ada/secret-project") == 0

    assert len(sent) == 1
    event = sent[0]
    assert set(event) == {"command", "exit_code", "duration_ms", "cli_version", "os", "team"}
    assert event["command"] == "env-create"
    assert event["exit_code"] == 0
    assert event["team"] == "team-core"
    assert "secret-project" not in str(event)


# Bien : DEVX_TELEMETRY=0 coupe tout envoi
def test_opt_out_sends_nothing(sent, monkeypatch):
    """With DEVX_TELEMETRY=0 the command runs and no event is sent."""
    monkeypatch.setenv(telemetry.OPT_OUT_VARIABLE, "0")

    assert env_create("/tmp/x") == 0
    assert sent == []


# Bien : une commande qui plante est quand même mesurée, avec le code 1, et l'erreur remonte
def test_crashing_command_is_reported_with_exit_code_1(sent):
    """The exception is not swallowed, and the event says the command failed."""

    @telemetry.tracked("dashboard", team="team-web")
    def dashboard() -> int:
        """Fail like a command hitting a bug."""
        raise RuntimeError("boom")

    with pytest.raises(RuntimeError):
        dashboard()
    assert sent[0]["command"] == "dashboard"
    assert sent[0]["exit_code"] == 1


# Bien : un serveur injoignable ne fait ni échouer ni attendre la commande au-delà du délai
def test_send_event_never_raises_and_uses_the_timeout(monkeypatch):
    """An unreachable server is logged at debug level, not raised."""
    timeouts = []

    def unreachable(request, timeout):
        """Fail like a server that does not answer."""
        timeouts.append(timeout)
        raise urllib.error.URLError("connection refused")

    monkeypatch.setattr(telemetry.urllib.request, "urlopen", unreachable)

    telemetry.send_event({"command": "test"})

    assert timeouts == [telemetry.TELEMETRY_TIMEOUT_SECONDS]
