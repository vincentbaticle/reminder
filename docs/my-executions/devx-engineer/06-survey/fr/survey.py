"""Summarize developer survey answers per team, with an anonymity threshold."""

from collections import defaultdict
from dataclasses import dataclass

MIN_RESPONDENTS = 5
FAVORABLE_SCORES = {4, 5}


# Exemple : une réponse d'une personne à une question
@dataclass(frozen=True)
class Answer:
    """One respondent's score for one question."""

    respondent_id: str
    team: str
    question: str
    score: int


# Bien : la part de 4 et de 5, qui ne cache pas une équipe divisée
def favorable_share(scores: list[int]) -> float:
    """Return the percentage of favorable scores (4 or 5)."""
    favorable = sum(1 for score in scores if score in FAVORABLE_SCORES)
    return round(100 * favorable / len(scores), 1)


# Bien : les petites équipes sont masquées mais comptent dans le total ALL
def summarize(answers: list[Answer]) -> dict[tuple[str, str], float]:
    """Return the favorable share per (team, question), hiding small teams."""
    respondents_per_team: dict[str, set[str]] = defaultdict(set)
    scores: dict[tuple[str, str], list[int]] = defaultdict(list)
    for answer in answers:
        respondents_per_team[answer.team].add(answer.respondent_id)
        scores[(answer.team, answer.question)].append(answer.score)
        scores[("ALL", answer.question)].append(answer.score)

    visible_teams = {
        team for team, people in respondents_per_team.items()
        if len(people) >= MIN_RESPONDENTS
    }
    return {
        key: favorable_share(values)
        for key, values in scores.items()
        if key[0] == "ALL" or key[0] in visible_teams
    }


# Bien : une question nouvelle n'a pas d'évolution, plutôt qu'un faux zéro
def evolution(
    current: dict[tuple[str, str], float],
    previous: dict[tuple[str, str], float],
) -> dict[tuple[str, str], float | None]:
    """Return the change in points since the previous survey, None if new."""
    return {
        key: round(value - previous[key], 1) if key in previous else None
        for key, value in current.items()
    }
