import pytest
from split_bill import split_bill


# Good: the business convention is written in a test
def test_split_gives_the_extra_cents_to_the_first_people():
    assert split_bill(1000, 3) == [334, 333, 333]


# Good: the case with no remainder
def test_split_exact_division():
    assert split_bill(900, 3) == [300, 300, 300]


# Good: the zero people edge case
def test_split_rejects_zero_people():
    with pytest.raises(ValueError):
        split_bill(1000, 0)
