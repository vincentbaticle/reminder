import pytest
from lru_cache import LRUCache


# Bien : mettre à jour une clé existante n'évince rien et garde la nouvelle valeur
def test_updating_an_existing_key_does_not_evict():
    cache = LRUCache(2)
    cache.put("a", 1)
    cache.put("b", 2)
    cache.put("a", 10)

    assert cache.get("a") == 10
    assert cache.get("b") == 2


# Bien : un put sur une clé existante compte comme une utilisation
def test_put_on_an_existing_key_counts_as_a_use():
    cache = LRUCache(2)
    cache.put("a", 1)
    cache.put("b", 2)
    cache.put("a", 10)
    cache.put("c", 3)

    assert cache.get("b") is None
    assert cache.get("a") == 10


# Bien : avec une capacité de 1, chaque nouvelle clé remplace la précédente
def test_capacity_one_keeps_only_the_last_key():
    cache = LRUCache(1)
    cache.put("a", 1)
    cache.put("b", 2)

    assert cache.get("a") is None
    assert cache.get("b") == 2


# Bien : une capacité nulle est refusée
def test_capacity_zero_is_rejected():
    with pytest.raises(ValueError):
        LRUCache(0)
