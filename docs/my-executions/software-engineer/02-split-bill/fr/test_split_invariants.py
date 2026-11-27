from hypothesis import given
from hypothesis import strategies as st
from split_bill import split_bill


# Bien : les trois invariants vérifiés sur des centaines d'entrées générées
@given(st.integers(min_value=0, max_value=10**9), st.integers(min_value=1, max_value=100))
def test_split_invariants(total_cents, people):
    shares = split_bill(total_cents, people)
    assert sum(shares) == total_cents
    assert len(shares) == people
    assert max(shares) - min(shares) <= 1
