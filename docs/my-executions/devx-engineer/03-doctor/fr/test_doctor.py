"""Tests for the workstation doctor script."""

import doctor


# Bien : on simule l'absence de la commande au lieu de dépendre du poste
def test_missing_command_is_reported_with_a_fix(monkeypatch):
    """A command absent from the PATH fails and suggests mise install."""
    monkeypatch.setattr(doctor.shutil, "which", lambda _: None)

    result = doctor.check_command("uv")

    assert not result.ok
    assert "mise install" in result.fix


# Bien : le cas limite de la chaîne vide est couvert
def test_empty_env_var_fails(monkeypatch):
    """An environment variable set to an empty string counts as missing."""
    monkeypatch.setenv("DATABASE_URL", "")

    assert not doctor.check_env_var("DATABASE_URL").ok


# Bien : le code de sortie et la correction affichée sont vérifiés ensemble
def test_main_returns_1_when_a_check_fails(monkeypatch, capsys):
    """The exit code is non-zero as soon as one check fails."""
    monkeypatch.setattr(
        doctor,
        "all_checks",
        lambda: [
            lambda: doctor.CheckResult("a", True),
            lambda: doctor.CheckResult("b", False, "fix b"),
        ],
    )

    assert doctor.main() == 1
    assert "fix b" in capsys.readouterr().out


# Bien : un Docker qui ne répond plus donne une correction au lieu de bloquer le script
def test_docker_timeout_is_reported(monkeypatch):
    """A Docker daemon that hangs is reported as down, with a restart fix."""

    def hang(*_args, **_kwargs):
        raise doctor.subprocess.TimeoutExpired("docker info", doctor.DOCKER_TIMEOUT_SECONDS)

    monkeypatch.setattr(doctor.shutil, "which", lambda _: "/usr/bin/docker")
    monkeypatch.setattr(doctor.subprocess, "run", hang)

    result = doctor.check_docker_running()

    assert not result.ok
    assert "redémarrer" in result.fix


# Bien : un port occupé est simulé, sans ouvrir de vrai port sur le poste
def test_busy_port_suggests_lsof(monkeypatch):
    """A port where something answers fails and tells how to find the process."""

    class BusySocket:
        """Fake socket whose connection always succeeds."""

        def __init__(self, *_args):
            """Accept the family and type arguments of socket.socket."""

        def __enter__(self):
            """Return the fake socket itself."""
            return self

        def __exit__(self, *_args):
            """Nothing to close."""

        def connect_ex(self, _address):
            """Return 0, the code of a successful connection."""
            return 0

    monkeypatch.setattr(doctor.socket, "socket", BusySocket)

    result = doctor.check_port_free(8000)

    assert not result.ok
    assert "lsof -i :8000" in result.fix


# Bien : chaque commande a sa propre vérification, pas trois fois la dernière
def test_all_checks_cover_each_required_command(monkeypatch):
    """The lambdas built in a loop each check their own command."""
    monkeypatch.setattr(doctor.shutil, "which", lambda command: None if command == "uv" else "/bin/x")
    names = {}
    for check in doctor.all_checks()[1:4]:
        result = check()
        names[result.name] = result.ok

    assert names == {"commande `docker`": True, "commande `uv`": False, "commande `git`": True}


# Bien : tous les échecs sont affichés d'un coup, pas seulement le premier
def test_main_prints_every_failure(monkeypatch, capsys):
    """Every failing check prints its fix, and the summary counts them."""
    monkeypatch.setattr(
        doctor,
        "all_checks",
        lambda: [
            lambda: doctor.CheckResult("a", False, "fix a"),
            lambda: doctor.CheckResult("b", True),
            lambda: doctor.CheckResult("c", False, "fix c"),
        ],
    )

    assert doctor.main() == 1
    out = capsys.readouterr().out
    assert "fix a" in out
    assert "fix c" in out
    assert "1/3 vérifications OK" in out
