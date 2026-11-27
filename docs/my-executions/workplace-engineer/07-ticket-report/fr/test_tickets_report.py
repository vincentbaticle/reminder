"""Tests for the ticket report, on a small invented export of one quarter."""

from collections import Counter
from pathlib import Path

from tickets_report import load

EXPORT = str(Path(__file__).parent / "tickets.csv")


# Bien : le temps passé met l'accès aux applications en tête, alors que le nombre y met les mots de passe
def test_ranking_by_hours_differs_from_ranking_by_count() -> None:
    stats, _ = load(EXPORT)
    by_hours = max(stats, key=lambda name: stats[name].total_hours)
    by_count = Counter({name: entry.count for name, entry in stats.items()}).most_common(1)[0][0]
    assert by_hours == "accès à une application"
    assert by_count == "réinitialisation de mot de passe"


# Bien : une ligne sans minutes est comptée à part, pas ajoutée comme zéro
def test_row_without_minutes_is_skipped_and_counted() -> None:
    stats, skipped = load(EXPORT)
    assert skipped == 1
    assert stats["réinitialisation de MFA"].minutes == [8, 6]


# Bien : une ligne sans catégorie reste visible, sous « non classé »
def test_row_without_category_is_kept_as_uncategorized() -> None:
    stats, _ = load(EXPORT)
    assert stats["non classé"].count == 1


# Bien : le taux de réouverture distingue un geste répétitif d'un problème à chercher
def test_reopen_counts() -> None:
    stats, _ = load(EXPORT)
    assert stats["Wi-Fi et réseau"].reopened == 1
    assert stats["accès à une application"].reopened == 1
    assert stats["réinitialisation de mot de passe"].reopened == 0
