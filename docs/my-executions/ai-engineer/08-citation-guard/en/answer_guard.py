import hashlib
import json
import unicodedata
from dataclasses import dataclass
from datetime import UTC, datetime

NOT_FOUND = "I did not find the answer in the documentation."
# Example: on a sensitive topic, an answer written and reviewed by the team, picked by keywords
CANONICAL = {
    frozenset({"leave", "carry"}): "Carrying over paid leave follows HR note 2026-03: see docs/hr/leave.md.",
}


# Example: a passage found by the search, with the index version
@dataclass(frozen=True)
class Passage:
    doc_id: str
    text: str


# Good: no accents, capitals or punctuation, to compare texts written differently
def normalise(text: str) -> str:
    text = unicodedata.normalize("NFKD", text.lower())
    text = "".join(c for c in text if not unicodedata.combining(c))
    return " ".join("".join(c if c.isalnum() else " " for c in text).split())


# Good: every citation must exist word for word in a passage that was really provided
def citations_are_real(answer: dict, passages: list[Passage]) -> bool:
    by_id = {p.doc_id: normalise(p.text) for p in passages}
    citations = answer.get("citations", [])
    return bool(citations) and all(
        c.get("doc_id") in by_id and normalise(c.get("quote", "")) in by_id[c["doc_id"]]
        for c in citations
    )


# Good: canonical answer first, otherwise the model's answer only if its citations hold
def final_answer(question: str, model_answer: dict, passages: list[Passage]) -> str:
    words = set(normalise(question).split())
    for keywords, text in CANONICAL.items():
        if keywords <= words:
            return text
    if not citations_are_real(model_answer, passages):
        return NOT_FOUND
    return model_answer["text"]


# Good: one trace per answer, to explain later why two people read two different things
def trace(question: str, answer: str, passages: list[Passage], model: str, index_version: str) -> str:
    return json.dumps({
        "at": datetime.now(UTC).isoformat(),
        "question_hash": hashlib.sha256(normalise(question).encode()).hexdigest()[:16],
        "model": model,
        "index_version": index_version,
        "passages": [p.doc_id for p in passages],
        "answer": answer,
    }, ensure_ascii=False)
