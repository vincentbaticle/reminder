from dataclasses import dataclass
from typing import Literal

from pydantic import BaseModel, Field, ValidationError

CONFIDENCE_THRESHOLD = 0.7
HUMAN_QUEUE = "human_review"


# Bien : la forme attendue, trois priorités possibles et une confiance entre 0 et 1
class Triage(BaseModel):
    priority: Literal["low", "normal", "urgent"]
    confidence: float = Field(ge=0, le=1)
    reason: str


# Exemple : le ticket tel que l'application le connaît
@dataclass
class Ticket:
    text: str
    customer_tier: Literal["free", "pro", "enterprise"]
    is_outage: bool


# Bien : la règle métier passe avant le modèle, le doute et le JSON cassé vont à un humain
def decide(raw_model_output: str, ticket: Ticket) -> str:
    if ticket.customer_tier == "enterprise" and ticket.is_outage:
        return "urgent"
    try:
        result = Triage.model_validate_json(raw_model_output)
    except ValidationError:
        return HUMAN_QUEUE
    if result.confidence < CONFIDENCE_THRESHOLD:
        return HUMAN_QUEUE
    return result.priority
