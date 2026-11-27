"""Run the osquery queries and the Fleet policies of the page on four invented Macs.

osquery is built on SQLite, so the tests use sqlite3 with osquery's split() function added.
"""

import re
import sqlite3
from pathlib import Path

import pytest

HERE = Path(__file__).parent
HOSTS = ("mac-ada", "mac-grace", "mac-linus", "mac-hedy")


# Exemple : la fonction split d'osquery, le n-ième morceau en coupant sur chacun des caractères donnés
def osquery_split(value: str | None, tokens: str, index: int) -> str | None:
    """Mimic osquery's split(string, tokens, index): empty pieces are dropped."""
    if value is None:
        return None
    pieces = [p for p in re.split(f"[{re.escape(tokens)}]", value) if p]
    return pieces[index] if 0 <= index < len(pieces) else None


def host(name: str) -> sqlite3.Connection:
    """One in-memory database per Mac, like osquery running on each device."""
    db = sqlite3.connect(":memory:")
    db.create_function("split", 3, osquery_split)
    db.executescript((HERE / "schema.sql").read_text(encoding="utf-8"))
    db.executescript((HERE / "hosts" / f"{name}.sql").read_text(encoding="utf-8"))
    return db


def run(name: str, query: str) -> list[tuple]:
    """Run one query on one Mac."""
    return host(name).execute(query).fetchall()


def query_file(name: str) -> str:
    """Read a query file shown in the page."""
    return (HERE / name).read_text(encoding="utf-8")


# Exemple : lecture minimale de policies.yml (noms et requêtes), sans bibliothèque YAML
def policies() -> list[tuple[str, str]]:
    """Return (name, query) for each policy of policies.yml."""
    found, name, query, in_query = [], None, [], False
    for line in (HERE / "policies.yml").read_text(encoding="utf-8").splitlines():
        if line.startswith("  - name: "):
            name = line.removeprefix("  - name: ")
        elif line.strip() == "query: >":
            in_query, query = True, []
        elif in_query and line.startswith("      "):
            query.append(line.strip())
        elif in_query:
            found.append((name, " ".join(query)))
            in_query = False
    return found


def passing_hosts(query: str) -> set[str]:
    """Fleet rule: a policy passes on a Mac when its query returns at least one row."""
    return {name for name in HOSTS if run(name, query)}


# Bien : une seule ligne par Mac, celle du volume racine, même avec un disque externe branché
@pytest.mark.parametrize(("name", "encrypted"), [("mac-ada", 1), ("mac-grace", 0), ("mac-linus", 1), ("mac-hedy", 1)])
def test_disk_encryption_reads_the_root_volume_only(name: str, encrypted: int) -> None:
    rows = run(name, query_file("disk_encryption.sql"))
    assert len(rows) == 1
    assert rows[0][0] == "/" and rows[0][3] == encrypted


# À éviter : la comparaison de textes perd le Mac le plus en retard, Chrome 99 chez grace
def test_string_comparison_loses_chrome_99() -> None:
    found = {name for name in HOSTS for _ in run(name, query_file("chrome_bad.sql"))}
    assert found == {"mac-linus"}


# Bien : la comparaison numérique trouve les deux versions vulnérables
def test_numeric_comparison_finds_every_old_chrome() -> None:
    found = {name: run(name, query_file("chrome_good.sql")) for name in HOSTS}
    assert found["mac-grace"] == [("Google Chrome.app", "99.0.4844.51")]
    assert found["mac-linus"] == [("Google Chrome.app", "130.0.6723.117")]
    assert found["mac-ada"] == found["mac-hedy"] == []


# Bien : os_version donne les numéros déjà séparés, comparables comme des nombres
def test_os_version_gives_numbers() -> None:
    assert run("mac-grace", query_file("os_version.sql")) == [("14.7.1", 14, 7, 1, "23H222")]


# Bien : chaque règle Fleet passe exactement sur les Mac conformes
def test_fleet_policies_pass_on_compliant_macs_only() -> None:
    disk, macos, chrome = (query for _, query in policies())
    assert passing_hosts(disk) == {"mac-ada", "mac-linus", "mac-hedy"}
    assert passing_hosts(macos) == {"mac-ada", "mac-hedy"}
    assert passing_hosts(chrome) == {"mac-ada", "mac-hedy"}


# À éviter : « Chrome est à jour » marque non conforme le Mac sans Chrome
def test_chrome_is_up_to_date_wording_fails_a_mac_without_chrome() -> None:
    naive = (
        "SELECT 1 FROM apps WHERE bundle_identifier = 'com.google.Chrome' "
        "AND CAST(split(bundle_short_version, '.', 0) AS INTEGER) >= 131"
    )
    assert passing_hosts(naive) == {"mac-ada"}


# À éviter : sans filtre sur la racine, la clé USB chiffrée de grace la fait passer pour conforme
def test_disk_policy_without_root_filter_lets_grace_pass() -> None:
    naive = (
        "SELECT 1 FROM mounts AS m JOIN disk_encryption AS d ON m.device_alias = d.name "
        "WHERE d.encrypted = 1"
    )
    assert "mac-grace" in passing_hosts(naive)
