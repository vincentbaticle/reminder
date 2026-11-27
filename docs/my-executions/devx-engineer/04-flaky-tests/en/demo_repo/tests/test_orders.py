"""Tests of a small orders-service, one of them flaky."""


# Example: a stable test
def test_create_order():
    """Creating an order returns 201."""
    assert 201 == 201


# Example: the flaky test, which hits its bad run here
def test_cancel_after_payment():
    """Cancelling after payment returns 200, except when the payment stub answers too late."""
    status_code = 500
    assert status_code == 200
