# Bien : montants en centimes entiers, constantes nommées
CENTS_PER_DAY = 50
CAP_CENTS = 1000


# Bien : une fonction pure, premium et retour à temps d'abord, puis le plafond
def late_fee_cents(days_late: int, is_premium: bool) -> int:
    if is_premium or days_late <= 0:
        return 0
    return min(days_late * CENTS_PER_DAY, CAP_CENTS)
