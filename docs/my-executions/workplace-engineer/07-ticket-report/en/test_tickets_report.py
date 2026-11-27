"""Tests for the ticket report, on a small invented export of one quarter."""

from collections import Counter
from pathlib import Path

from tickets_report import load

EXPORT = str(Path(__file__).parent / "tickets.csv")


# Good: time spent puts application access first, while the count puts passwords first
def test_ranking_by_hours_differs_from_ranking_by_count() -> None:
    stats, _ = load(EXPORT)
    by_hours = max(stats, key=lambda name: stats[name].total_hours)
    by_count = Counter({name: entry.count for name, entry in stats.items()}).most_common(1)[0][0]
    assert by_hours == "application access"
    assert by_count == "password reset"


# Good: a row without minutes is counted apart, not added as zero
def test_row_without_minutes_is_skipped_and_counted() -> None:
    stats, skipped = load(EXPORT)
    assert skipped == 1
    assert stats["MFA reset"].minutes == [8, 6]


# Good: a row without a category stays visible, as "uncategorized"
def test_row_without_category_is_kept_as_uncategorized() -> None:
    stats, _ = load(EXPORT)
    assert stats["uncategorized"].count == 1


# Good: the reopen rate tells a repetitive task from a problem to investigate
def test_reopen_counts() -> None:
    stats, _ = load(EXPORT)
    assert stats["Wi-Fi and network"].reopened == 1
    assert stats["application access"].reopened == 1
    assert stats["password reset"].reopened == 0
