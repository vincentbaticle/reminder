import json

from answer_guard import NOT_FOUND, Passage, final_answer, trace

PASSAGES = [Passage("retention-2", "Application logs are kept 30 days, then deleted.")]


# Good: an exact quote lets the answer through
def test_answer_with_a_real_quote_is_kept():
    answer = {"text": "30 days.", "citations": [{"doc_id": "retention-2", "quote": "kept 30 days"}]}
    assert final_answer("How long are logs kept?", answer, PASSAGES) == "30 days."


# Good: an invented quote, even a plausible one, gives an explicit refusal
def test_invented_quote_gives_not_found():
    answer = {"text": "90 days.", "citations": [{"doc_id": "retention-2", "quote": "kept 90 days"}]}
    assert final_answer("How long are logs kept?", answer, PASSAGES) == NOT_FOUND


def test_answer_without_citation_gives_not_found():
    assert final_answer("Log retention?", {"text": "30 days."}, PASSAGES) == NOT_FOUND


# Good: two wordings of a sensitive question get the same reviewed answer
def test_sensitive_question_gets_the_canonical_answer_whatever_the_wording():
    first = final_answer("Can I carry over my paid leave?", {}, [])
    second = final_answer("Paid leave: carry over possible?", {}, [])
    assert first == second
    assert "HR note" in first


def test_trace_keeps_model_and_index_versions():
    record = json.loads(trace("Log retention?", "30 days.", PASSAGES, "model-x-2026-05", "idx-2026-11-20"))
    assert record["model"] == "model-x-2026-05"
    assert record["passages"] == ["retention-2"]
