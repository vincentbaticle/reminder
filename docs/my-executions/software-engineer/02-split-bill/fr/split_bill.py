# Bien : les entrées invalides sont refusées, le reste est réparti sur les premières parts
def split_bill(total_cents: int, people: int) -> list[int]:
    if people <= 0:
        raise ValueError("people must be positive")
    if total_cents < 0:
        raise ValueError("total must not be negative")
    share, remainder = divmod(total_cents, people)
    return [share + 1 if index < remainder else share for index in range(people)]
