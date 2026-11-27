import re
from dataclasses import dataclass, field

EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
CARD_CANDIDATE = re.compile(r"\b(?:\d[ -]?){13,19}\b")
ROUTES = {"chat-default": ["provider-a/large", "provider-b/medium"], "chat-cheap": ["provider-b/small"]}


# Good: the Luhn checksum avoids masking a 16-digit order number
def is_card_number(candidate: str) -> bool:
    digits = [int(d) for d in re.sub(r"\D", "", candidate)]
    checksum = 0
    for index, digit in enumerate(reversed(digits)):
        if index % 2:
            digit = digit * 2 - 9 if digit > 4 else digit * 2
        checksum += digit
    return checksum % 10 == 0


# Good: masking happens before the text leaves the company
def mask(text: str) -> str:
    text = EMAIL.sub("[EMAIL]", text)
    return CARD_CANDIDATE.sub(lambda m: "[CARD]" if is_card_number(m.group()) else m.group(), text)


# Good: one token counter per team and per day, a clear refusal beyond it
@dataclass
class Quotas:
    daily_limit: dict[str, int]
    used: dict[str, int] = field(default_factory=dict)

    def consume(self, team: str, tokens: int) -> bool:
        spent = self.used.get(team, 0)
        if spent + tokens > self.daily_limit.get(team, 0):
            return False
        self.used[team] = spent + tokens
        return True


# Good: a logical name becomes the first real model available
def route(logical_name: str, unavailable: set[str]) -> str:
    for model in ROUTES[logical_name]:
        if model not in unavailable:
            return model
    raise RuntimeError(f"no model available for {logical_name}")
