import pytest
from triage import HUMAN_QUEUE, Ticket, decide

PRO_BUG = Ticket("The export button no longer responds", "pro", is_outage=False)
ENTERPRISE_OUTAGE = Ticket("Nothing has worked since 9 am", "enterprise", is_outage=True)


# Good: one row per answer shape the model really produces, the bad ones included
@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        pytest.param('{"priority": "normal", "confidence": 0.9, "reason": "bug"}', "normal", id="valid-answer"),
        pytest.param('{"priority": "medium", "confidence": 0.9, "reason": "bug"}', HUMAN_QUEUE, id="unknown-value"),
        pytest.param('Here is my opinion: {"priority": "low"}', HUMAN_QUEUE, id="text-around-the-json"),
        pytest.param('{"priority": "low", "confidence": 0.4, "reason": "unclear"}', HUMAN_QUEUE, id="low-confidence"),
        pytest.param('{"priority": "low", "confidence": 1.7, "reason": "x"}', HUMAN_QUEUE, id="confidence-above-1"),
        pytest.param("", HUMAN_QUEUE, id="empty-answer"),
    ],
)
def test_decide_never_returns_an_unknown_value(raw, expected):
    assert decide(raw, PRO_BUG) == expected


# Good: the business rule wins even when the model is confidently wrong
def test_enterprise_outage_is_urgent_whatever_the_model_says():
    raw = '{"priority": "low", "confidence": 0.99, "reason": "simple question"}'
    assert decide(raw, ENTERPRISE_OUTAGE) == "urgent"
