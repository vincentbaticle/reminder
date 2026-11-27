"""Tests for the JUnit XML collector."""

from pathlib import Path

from collector import CaseRun, parse_report

HERE = Path(__file__).parent


# Bien : le rapport de référence donne une ligne par test, avec le commit et le pipeline
def test_reference_report_gives_one_row_per_test():
    """report.xml holds one passed and one failed test."""
    rows = parse_report(HERE / "report.xml", "abc123", 101)

    assert rows == [
        CaseRun("tests.test_orders::test_create", "abc123", 101, "passed", 0.12),
        CaseRun("tests.test_orders::test_cancel", "abc123", 101, "failed", 1.03),
    ]


# Bien : une erreur compte comme un échec, un test ignoré reste à part
def test_error_is_a_failure_and_skipped_is_kept_apart(tmp_path):
    """error becomes failed, skipped stays skipped, a missing time becomes 0."""
    report = tmp_path / "report.xml"
    report.write_text(
        '<testsuite name="pytest">'
        '<testcase classname="tests.test_db" name="test_setup"><error message="boom"/></testcase>'
        '<testcase classname="tests.test_db" name="test_slow"><skipped/></testcase>'
        "</testsuite>",
        encoding="utf-8",
    )

    rows = parse_report(report, "def456", 102)

    assert [(row.status, row.duration_s) for row in rows] == [("failed", 0.0), ("skipped", 0.0)]
