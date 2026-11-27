from dataclasses import dataclass

MILLION = 1_000_000
DAYS_PER_MONTH = 30


# Example: price per million tokens, example values to replace with the provider's price list
@dataclass(frozen=True)
class Prices:
    input: float = 3.00
    output: float = 15.00
    cache_read_ratio: float = 0.10
    cache_write_ratio: float = 1.25


# Example: the shape of one assistant request
@dataclass(frozen=True)
class Request:
    stable_prefix: int
    variable_input: int
    output: int


# Good: the cost of one request, with or without a cache on the stable prefix
def request_cost(req: Request, prices: Prices, cache_hit_rate: float = 0.0) -> float:
    prefix_price = prices.input
    if cache_hit_rate:
        hit, miss = cache_hit_rate, 1 - cache_hit_rate
        prefix_price = prices.input * (hit * prices.cache_read_ratio + miss * prices.cache_write_ratio)
    return (
        req.stable_prefix * prefix_price
        + req.variable_input * prices.input
        + req.output * prices.output
    ) / MILLION


# Good: from unit cost to monthly cost, the order of magnitude management asks for
def monthly_cost(req: Request, requests_per_day: int, prices: Prices, cache_hit_rate: float = 0.0) -> float:
    return request_cost(req, prices, cache_hit_rate) * requests_per_day * DAYS_PER_MONTH


if __name__ == "__main__":
    req = Request(stable_prefix=6_000, variable_input=500, output=400)
    prices = Prices()
    print(f"per request, no cache: {request_cost(req, prices):.4f} $")
    print(f"per month, no cache:   {monthly_cost(req, 20_000, prices):,.0f} $")
    print(f"per month, 90% cache:  {monthly_cost(req, 20_000, prices, 0.9):,.0f} $")
