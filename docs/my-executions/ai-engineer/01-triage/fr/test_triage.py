import pytest
from triage import HUMAN_QUEUE, Ticket, decide

PRO_BUG = Ticket("Le bouton export ne répond plus", "pro", is_outage=False)
ENTERPRISE_OUTAGE = Ticket("Plus rien ne marche depuis 9 h", "enterprise", is_outage=True)


# Bien : une ligne par forme de réponse que le modèle produit vraiment, y compris les mauvaises
@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        pytest.param('{"priority": "normal", "confidence": 0.9, "reason": "bug"}', "normal", id="reponse-valide"),
        pytest.param('{"priority": "medium", "confidence": 0.9, "reason": "bug"}', HUMAN_QUEUE, id="valeur-inconnue"),
        pytest.param('Voici mon avis : {"priority": "low"}', HUMAN_QUEUE, id="texte-autour-du-json"),
        pytest.param('{"priority": "low", "confidence": 0.4, "reason": "flou"}', HUMAN_QUEUE, id="confiance-faible"),
        pytest.param('{"priority": "low", "confidence": 1.7, "reason": "x"}', HUMAN_QUEUE, id="confiance-sup-a-1"),
        pytest.param("", HUMAN_QUEUE, id="reponse-vide"),
    ],
)
def test_decide_never_returns_an_unknown_value(raw, expected):
    assert decide(raw, PRO_BUG) == expected


# Bien : la règle métier gagne même quand le modèle se trompe avec assurance
def test_enterprise_outage_is_urgent_whatever_the_model_says():
    raw = '{"priority": "low", "confidence": 0.99, "reason": "question simple"}'
    assert decide(raw, ENTERPRISE_OUTAGE) == "urgent"
