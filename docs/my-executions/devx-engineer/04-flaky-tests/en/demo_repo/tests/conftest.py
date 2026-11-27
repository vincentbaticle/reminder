"""Pytest hooks shared by the whole test suite."""

from pathlib import Path

import pytest

QUARANTINE_FILE = Path(__file__).parent.parent / "quarantine.txt"


# Good: the ticket reference after # is ignored, a missing file breaks nothing
def load_quarantine() -> set[str]:
    """Read quarantined test ids, ignoring the trailing ticket reference."""
    if not QUARANTINE_FILE.exists():
        return set()
    lines = QUARANTINE_FILE.read_text().splitlines()
    return {line.split("#")[0].strip() for line in lines if line.strip()}


# Good: non-strict xfail, the test still runs but no longer blocks the MR
def pytest_collection_modifyitems(config, items):
    """Mark quarantined tests as non-blocking, while still running them."""
    quarantined = load_quarantine()
    for item in items:
        if item.nodeid in quarantined:
            item.add_marker(pytest.mark.xfail(reason="quarantine", strict=False))
