from split_bill import split_bill


# Exemple : le test du collègue, qui échouait avec la division entière, passe maintenant
def test_split_keeps_the_total():
    shares = split_bill(1000, 3)
    assert sum(shares) == 1000
