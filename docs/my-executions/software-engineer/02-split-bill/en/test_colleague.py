from split_bill import split_bill


# Example: the colleague's test, which failed with integer division, now passes
def test_split_keeps_the_total():
    shares = split_bill(1000, 3)
    assert sum(shares) == 1000
