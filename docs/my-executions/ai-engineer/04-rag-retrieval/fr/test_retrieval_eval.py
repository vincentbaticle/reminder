from retrieval_eval import CASES, Case, evaluate


# Bien : le jeu d'évaluation devient un seuil qui bloque une régression de la recherche
def test_recall_stays_above_threshold():
    assert evaluate(CASES)["recall_at_k"] >= 0.8


def test_unanswerable_question_is_refused():
    assert evaluate([Case("Quel est le salaire d'un stagiaire ?", None), CASES[0]])["refusal_rate"] == 1.0


def test_failures_are_listed_for_reading():
    report = evaluate(CASES)
    assert any("des traces" in failure for failure in report["failures"])
