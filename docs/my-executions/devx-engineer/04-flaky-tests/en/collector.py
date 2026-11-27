"""Load JUnit XML reports into rows ready to be stored in test_runs."""

from dataclasses import dataclass
from pathlib import Path

from defusedxml import ElementTree


# Good: one row per run, with the commit that reveals flakiness
@dataclass(frozen=True)
class CaseRun:
    """One execution of one test case in one pipeline."""

    test_name: str
    commit_sha: str
    pipeline_id: int
    status: str
    duration_s: float


# Good: an error counts as a failure, as in CI
def status_of(testcase) -> str:
    """Return passed, failed or skipped for a JUnit testcase element."""
    if testcase.find("failure") is not None or testcase.find("error") is not None:
        return "failed"
    if testcase.find("skipped") is not None:
        return "skipped"
    return "passed"


# Good: defusedxml reads a file whose content we do not fully control
def parse_report(path: Path, commit_sha: str, pipeline_id: int) -> list[CaseRun]:
    """Parse one JUnit XML report into CaseRun rows."""
    root = ElementTree.parse(path).getroot()
    return [
        CaseRun(
            test_name=f"{case.get('classname')}::{case.get('name')}",
            commit_sha=commit_sha,
            pipeline_id=pipeline_id,
            status=status_of(case),
            duration_s=float(case.get("time") or 0),
        )
        for case in root.iter("testcase")
    ]
