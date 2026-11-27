"""Tests for the template drift report."""

from pathlib import Path

from drift_report import drift_report, template_version
from packaging.version import Version

HERE = Path(__file__).parent
UNKNOWN = "unknown"


# Good: late repositories and those without a readable version come out, the up-to-date one does not
def test_report_lists_late_and_unknown_repositories():
    """Sample repositories against the latest template version 4.2.0."""
    rows = drift_report(HERE / "repos", Version("4.2.0"))

    assert rows == [
        ("billing-service", "4.0.1", 0),
        ("notifications-service", UNKNOWN, -1),
        ("orders-service", "2.3.0", 2),
        ("search-service", UNKNOWN, -1),
    ]


# Good: an empty answers file does not crash the script
def test_empty_answers_file_gives_no_version(tmp_path):
    """yaml.safe_load returns None on an empty file, the script treats it as unknown."""
    (tmp_path / ".copier-answers.yml").write_text("", encoding="utf-8")

    assert template_version(tmp_path) is None


# Good: the v of the tag is stripped before comparing
def test_tag_prefix_is_stripped(tmp_path):
    """_commit: v4.10.0 is newer than 4.9.0, compared as versions, not as text."""
    (tmp_path / ".copier-answers.yml").write_text("_commit: v4.10.0\n", encoding="utf-8")

    assert template_version(tmp_path) == Version("4.10.0") > Version("4.9.0")
