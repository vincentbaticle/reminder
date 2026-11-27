"""Tests for the quarantine hook, run on a small fake repository."""

import shutil
from pathlib import Path

DEMO_REPO = Path(__file__).parent / "demo_repo"


# Bien : le test en quarantaine tourne toujours, mais son échec ne bloque plus
def test_quarantined_test_runs_without_blocking(pytester):
    """The flaky test is reported as xfailed and the run exits with 0."""
    shutil.copytree(DEMO_REPO, pytester.path, dirs_exist_ok=True)

    result = pytester.runpytest("-p", "no:cacheprovider", "-rx")

    result.assert_outcomes(passed=1, xfailed=1)
    assert result.ret == 0
    result.stdout.fnmatch_lines(["*XFAIL*test_cancel_after_payment*quarantine*"])


# Bien : sans le fichier de quarantaine, le même échec bloque la MR
def test_without_quarantine_file_the_failure_blocks(pytester):
    """A missing quarantine.txt breaks nothing: the hook simply marks no test."""
    shutil.copytree(DEMO_REPO, pytester.path, dirs_exist_ok=True)
    (pytester.path / "quarantine.txt").unlink()

    result = pytester.runpytest("-p", "no:cacheprovider")

    result.assert_outcomes(passed=1, failed=1)
    assert result.ret == 1
