import pytest
from gateway import Quotas, mask, route


# Good: a real test card is masked, an order number of the same length is not
def test_masks_email_and_valid_card_only():
    text = "Customer ada@shop.test, card 4111 1111 1111 1111, order 1234567812345678"
    assert mask(text) == "Customer [EMAIL], card [CARD], order 1234567812345678"


def test_quota_refuses_the_call_that_would_exceed_the_limit():
    quotas = Quotas(daily_limit={"team-support": 1000})
    assert quotas.consume("team-support", 800)
    assert not quotas.consume("team-support", 300)
    assert quotas.used["team-support"] == 800


def test_unknown_team_has_no_quota():
    assert not Quotas(daily_limit={}).consume("team-x", 1)


def test_route_falls_back_when_first_model_is_down():
    assert route("chat-default", unavailable={"provider-a/large"}) == "provider-b/medium"


def test_route_fails_loudly_when_nothing_is_left():
    with pytest.raises(RuntimeError):
        route("chat-cheap", unavailable={"provider-b/small"})
