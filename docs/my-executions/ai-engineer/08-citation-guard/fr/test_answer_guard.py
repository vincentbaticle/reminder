import json

from answer_guard import NOT_FOUND, Passage, final_answer, trace

PASSAGES = [Passage("retention-2", "Les logs applicatifs sont gardés 30 jours puis supprimés.")]


# Bien : une citation exacte laisse passer la réponse
def test_answer_with_a_real_quote_is_kept():
    answer = {"text": "30 jours.", "citations": [{"doc_id": "retention-2", "quote": "gardés 30 jours"}]}
    assert final_answer("Combien de temps garde-t-on les logs ?", answer, PASSAGES) == "30 jours."


# Bien : une citation inventée, même plausible, donne un refus explicite
def test_invented_quote_gives_not_found():
    answer = {"text": "90 jours.", "citations": [{"doc_id": "retention-2", "quote": "gardés 90 jours"}]}
    assert final_answer("Combien de temps garde-t-on les logs ?", answer, PASSAGES) == NOT_FOUND


def test_answer_without_citation_gives_not_found():
    assert final_answer("Durée des logs ?", {"text": "30 jours."}, PASSAGES) == NOT_FOUND


# Bien : deux formulations d'une question sensible donnent la même réponse relue
def test_sensitive_question_gets_the_canonical_answer_whatever_the_wording():
    first = final_answer("Puis-je reporter mes congés payés ?", {}, [])
    second = final_answer("congés payés : report possible ?", {}, [])
    assert first == second
    assert "note RH" in first


def test_trace_keeps_model_and_index_versions():
    record = json.loads(trace("Durée des logs ?", "30 jours.", PASSAGES, "model-x-2026-05", "idx-2026-11-20"))
    assert record["model"] == "model-x-2026-05"
    assert record["passages"] == ["retention-2"]
