from retrieval_eval import CASES, Case, evaluate


# Good: the eval set becomes a threshold that blocks a search regression
def test_recall_stays_above_threshold():
    assert evaluate(CASES)["recall_at_k"] >= 0.8


def test_unanswerable_question_is_refused():
    assert evaluate([Case("What is the salary of an intern?", None), CASES[0]])["refusal_rate"] == 1.0


def test_failures_are_listed_for_reading():
    report = evaluate(CASES)
    assert any("for traces" in failure for failure in report["failures"])
