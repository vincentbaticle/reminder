"""Tests for the devx CLI usage telemetry."""

import urllib.error

import pytest
import telemetry


# Example: replaces the network call with a list, no test calls the real server
@pytest.fixture
def sent(monkeypatch):
    """Capture the events instead of sending them."""
    events = []
    monkeypatch.setattr(telemetry, "send_event", events.append)
    monkeypatch.delenv(telemetry.OPT_OUT_VARIABLE, raising=False)
    return events


# Example: a CLI command, which receives a path that must never be sent
@telemetry.tracked("env-create", team="team-core")
def env_create(path: str) -> int:
    """Pretend to create an environment from a local path."""
    return 0


# Good: only the six planned fields leave, never the command's arguments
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


# Good: DEVX_TELEMETRY=0 stops every send
def test_opt_out_sends_nothing(sent, monkeypatch):
    """With DEVX_TELEMETRY=0 the command runs and no event is sent."""
    monkeypatch.setenv(telemetry.OPT_OUT_VARIABLE, "0")

    assert env_create("/tmp/x") == 0
    assert sent == []


# Good: a command that crashes is still measured, with code 1, and the error goes up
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


# Good: an unreachable server neither fails the command nor makes it wait beyond the timeout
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
