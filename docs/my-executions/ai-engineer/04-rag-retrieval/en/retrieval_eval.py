import re
from dataclasses import dataclass

STOP_WORDS = {
    "the", "a", "an", "of", "for", "to", "on", "in", "and", "is", "are", "can", "we",
    "how", "what", "when", "long",
}

# Example: three passages of the docs, already chunked
DOCS = {
    "retention-2": "Application logs are kept 30 days, then deleted.",
    "gdpr-4": "Customers' personal data is deleted 3 years after their last purchase.",
    "deploy-1": "A production deployment happens on Tuesday or Thursday, never on Friday.",
}


# Example: one question of the eval set, with the passage that holds the answer (None if the docs do not answer)
@dataclass
class Case:
    question: str
    expected: str | None


# Example: normalised words, lower case and without stop words
def words(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP_WORDS}


# Example: a toy search engine, score = words in common; the real one would be a vector index
def search(question: str, k: int = 3) -> list[tuple[str, int]]:
    q = words(question)
    scored = [(doc_id, len(q & words(text))) for doc_id, text in DOCS.items()]
    scored = [item for item in scored if item[1] > 0]
    return sorted(scored, key=lambda item: -item[1])[:k]


# Good: recall@k, MRR and refusals measured on the same set, with the list of failures to read
def evaluate(cases: list[Case], k: int = 3, min_score: int = 2) -> dict:
    hits, reciprocal_ranks, refusals_ok, failures = 0, [], 0, []
    answerable = [c for c in cases if c.expected]
    for case in cases:
        results = [doc for doc, score in search(case.question, k) if score >= min_score]
        if case.expected is None:
            refusals_ok += not results
            if results:
                failures.append(f"should have refused: {case.question} -> {results}")
            continue
        if case.expected in results:
            hits += 1
            reciprocal_ranks.append(1 / (results.index(case.expected) + 1))
        else:
            reciprocal_ranks.append(0.0)
            failures.append(f"missed: {case.question} -> {results}")
    unanswerable = len(cases) - len(answerable)
    return {
        "recall_at_k": hits / len(answerable),
        "mrr": sum(reciprocal_ranks) / len(answerable),
        "refusal_rate": refusals_ok / unanswerable if unanswerable else None,
        "failures": failures,
    }


CASES = [
    Case("How long are application logs kept?", "retention-2"),
    Case("When is customers' personal data deleted?", "gdpr-4"),
    Case("Can we deploy to production on Friday?", "deploy-1"),
    Case("What is the retention period for traces?", "retention-2"),
    Case("Is customers' data kept for 30 days?", "gdpr-4"),
    Case("What is the salary of an intern?", None),
]

if __name__ == "__main__":
    for key, value in evaluate(CASES).items():
        print(key, value)
