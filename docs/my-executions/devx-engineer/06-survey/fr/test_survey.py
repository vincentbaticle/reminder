"""Tests for the survey summary."""

from survey import Answer, evolution, favorable_share, summarize


# Exemple : fabrique une réponse par personne pour une seule question
def answers_for(team: str, people: int, score: int) -> list[Answer]:
    """Build one answer per person for a single question."""
    return [Answer(f"{team}-{i}", team, "ci_fast_enough", score) for i in range(people)]


# Bien : le seuil d'anonymat et le total sont vérifiés dans le même test
def test_team_below_threshold_is_hidden_but_counted_in_total():
    """A 3-person team is not shown alone, but still counts in ALL."""
    answers = answers_for("team-core", 6, 5) + answers_for("team-tiny", 3, 1)

    result = summarize(answers)

    assert ("team-tiny", "ci_fast_enough") not in result
    assert result[("team-core", "ci_fast_enough")] == 100.0
    assert result[("ALL", "ci_fast_enough")] == round(100 * 6 / 9, 1)


# Bien : une équipe divisée en deux donne 50 %, là où une moyenne afficherait un 3 sans relief
def test_favorable_share_shows_a_divided_team():
    """Half 1s and half 5s give a 50 % favorable share, not a neutral average."""
    assert favorable_share([1, 1, 5, 5]) == 50.0


# Bien : une personne qui répond à plusieurs questions compte une seule fois pour le seuil
def test_threshold_counts_people_not_answers():
    """Four people answering three questions each stay below the threshold of five."""
    answers = [
        Answer(f"p{i}", "team-web", question, 4)
        for i in range(4)
        for question in ("ci_fast_enough", "docs_findable", "setup_under_an_hour")
    ]

    result = summarize(answers)

    assert all(team == "ALL" for team, _ in result)


# Bien : une question nouvelle a une évolution vide, pas un faux +62 points
def test_new_question_has_no_evolution():
    """Only questions asked last quarter get a change in points."""
    current = {("ALL", "ci_fast_enough"): 41.0, ("ALL", "setup_under_an_hour"): 35.0}
    previous = {("ALL", "ci_fast_enough"): 29.0}

    assert evolution(current, previous) == {
        ("ALL", "ci_fast_enough"): 12.0,
        ("ALL", "setup_under_an_hour"): None,
    }
