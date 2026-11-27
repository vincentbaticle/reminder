import random

from legacy import calc
from order_total import order_total


# Bien : l'ancienne et la nouvelle version comparées sur 10 000 commandes aléatoires
def test_refactoring_is_equivalent():
    for _ in range(10_000):
        items = [
            {"price": round(random.uniform(0, 100), 2), "qty": random.randint(1, 5)}
            for _ in range(random.randint(1, 4))
        ]
        tier = random.choice(["gold", "silver", None, "unknown"])
        assert order_total({"items": items}, tier) == calc({"items": items}, tier)
