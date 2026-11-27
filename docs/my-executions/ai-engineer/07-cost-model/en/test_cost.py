import pytest
from cost import Prices, Request, monthly_cost, request_cost


# Good: a calculation checkable by hand guards the spreadsheet
def test_request_cost_without_cache():
    req = Request(stable_prefix=6_000, variable_input=500, output=400)
    assert request_cost(req, Prices()) == pytest.approx(0.0255)


def test_cache_lowers_the_monthly_bill():
    req = Request(stable_prefix=6_000, variable_input=500, output=400)
    assert monthly_cost(req, 20_000, Prices(), 0.9) < monthly_cost(req, 20_000, Prices())


def test_a_cold_cache_costs_more_than_no_cache():
    req = Request(stable_prefix=6_000, variable_input=0, output=0)
    assert request_cost(req, Prices(), cache_hit_rate=0.01) > request_cost(req, Prices())
