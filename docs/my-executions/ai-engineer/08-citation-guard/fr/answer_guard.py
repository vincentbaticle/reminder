import hashlib
import json
import unicodedata
from dataclasses import dataclass
from datetime import UTC, datetime

NOT_FOUND = "Je n'ai pas trouvé la réponse dans la documentation."
# Exemple : sur un sujet sensible, une réponse écrite et relue par l'équipe, choisie par mots-clés
CANONICAL = {
    frozenset({"conges", "payes"}): "Le report des congés payés suit la note RH 2026-03 : voir docs/rh/conges.md.",
}


# Exemple : un passage trouvé par la recherche, avec la version de l'index
@dataclass(frozen=True)
class Passage:
    doc_id: str
    text: str


# Bien : sans accents, majuscules ni ponctuation, pour comparer des textes écrits différemment
def normalise(text: str) -> str:
    text = unicodedata.normalize("NFKD", text.lower())
    text = "".join(c for c in text if not unicodedata.combining(c))
    return " ".join("".join(c if c.isalnum() else " " for c in text).split())


# Bien : chaque citation doit exister mot pour mot dans un passage réellement fourni
def citations_are_real(answer: dict, passages: list[Passage]) -> bool:
    by_id = {p.doc_id: normalise(p.text) for p in passages}
    citations = answer.get("citations", [])
    return bool(citations) and all(
        c.get("doc_id") in by_id and normalise(c.get("quote", "")) in by_id[c["doc_id"]]
        for c in citations
    )


# Bien : réponse canonique d'abord, sinon réponse du modèle seulement si ses citations tiennent
def final_answer(question: str, model_answer: dict, passages: list[Passage]) -> str:
    words = set(normalise(question).split())
    for keywords, text in CANONICAL.items():
        if keywords <= words:
            return text
    if not citations_are_real(model_answer, passages):
        return NOT_FOUND
    return model_answer["text"]


# Bien : une trace par réponse, pour expliquer plus tard pourquoi deux personnes ont lu deux choses
def trace(question: str, answer: str, passages: list[Passage], model: str, index_version: str) -> str:
    return json.dumps({
        "at": datetime.now(UTC).isoformat(),
        "question_hash": hashlib.sha256(normalise(question).encode()).hexdigest()[:16],
        "model": model,
        "index_version": index_version,
        "passages": [p.doc_id for p in passages],
        "answer": answer,
    }, ensure_ascii=False)
