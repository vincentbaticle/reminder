"""Tests of a small orders-service, one of them flaky."""


# Exemple : un test stable
def test_create_order():
    """Creating an order returns 201."""
    assert 201 == 201


# Exemple : le test instable, qui tombe ici sur son mauvais lancement
def test_cancel_after_payment():
    """Cancelling after payment returns 200, except when the payment stub answers too late."""
    status_code = 500
    assert status_code == 200
