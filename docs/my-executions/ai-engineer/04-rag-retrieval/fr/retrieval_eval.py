import re
from dataclasses import dataclass

STOP_WORDS = {
    "le", "la", "les", "de", "des", "du", "un", "une", "et", "on", "est", "en", "a",
    "combien", "quel", "quelle", "comment",
}

# Exemple : trois passages de la doc, déjà découpés
DOCS = {
    "retention-2": "Les logs applicatifs sont gardés 30 jours puis supprimés.",
    "rgpd-4": "Les données personnelles des clients sont supprimées 3 ans après le dernier achat.",
    "deploy-1": "Un déploiement en production se fait le mardi ou le jeudi, jamais le vendredi.",
}


# Exemple : une question du jeu d'évaluation, avec le passage qui contient la réponse (None si la doc ne répond pas)
@dataclass
class Case:
    question: str
    expected: str | None


# Exemple : des mots normalisés, sans accents ni mots vides
def words(text: str) -> set[str]:
    table = str.maketrans("éèêàùç", "eeeauc")
    return {w for w in re.findall(r"[a-z0-9]+", text.lower().translate(table)) if w not in STOP_WORDS}


# Exemple : un moteur de recherche jouet, score = mots en commun ; le vrai serait un index de vecteurs
def search(question: str, k: int = 3) -> list[tuple[str, int]]:
    q = words(question)
    scored = [(doc_id, len(q & words(text))) for doc_id, text in DOCS.items()]
    scored = [item for item in scored if item[1] > 0]
    return sorted(scored, key=lambda item: -item[1])[:k]


# Bien : recall@k, MRR et refus mesurés sur le même jeu, avec la liste des échecs à lire
def evaluate(cases: list[Case], k: int = 3, min_score: int = 2) -> dict:
    hits, reciprocal_ranks, refusals_ok, failures = 0, [], 0, []
    answerable = [c for c in cases if c.expected]
    for case in cases:
        results = [doc for doc, score in search(case.question, k) if score >= min_score]
        if case.expected is None:
            refusals_ok += not results
            if results:
                failures.append(f"devait refuser : {case.question} -> {results}")
            continue
        if case.expected in results:
            hits += 1
            reciprocal_ranks.append(1 / (results.index(case.expected) + 1))
        else:
            reciprocal_ranks.append(0.0)
            failures.append(f"manqué : {case.question} -> {results}")
    unanswerable = len(cases) - len(answerable)
    return {
        "recall_at_k": hits / len(answerable),
        "mrr": sum(reciprocal_ranks) / len(answerable),
        "refusal_rate": refusals_ok / unanswerable if unanswerable else None,
        "failures": failures,
    }


CASES = [
    Case("Combien de temps garde-t-on les logs applicatifs ?", "retention-2"),
    Case("Quand supprime-t-on les données personnelles des clients ?", "rgpd-4"),
    Case("Peut-on déployer en production le vendredi ?", "deploy-1"),
    Case("Quelle est la durée de rétention des traces ?", "retention-2"),
    Case("Les données des clients sont-elles gardées 30 jours ?", "rgpd-4"),
    Case("Quel est le salaire d'un stagiaire ?", None),
]

if __name__ == "__main__":
    for key, value in evaluate(CASES).items():
        print(key, value)
