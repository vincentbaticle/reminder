import pytest
from lru_cache import LRUCache


# Good: updating an existing key evicts nothing and keeps the new value
def test_updating_an_existing_key_does_not_evict():
    cache = LRUCache(2)
    cache.put("a", 1)
    cache.put("b", 2)
    cache.put("a", 10)

    assert cache.get("a") == 10
    assert cache.get("b") == 2


# Good: a put on an existing key counts as a use
def test_put_on_an_existing_key_counts_as_a_use():
    cache = LRUCache(2)
    cache.put("a", 1)
    cache.put("b", 2)
    cache.put("a", 10)
    cache.put("c", 3)

    assert cache.get("b") is None
    assert cache.get("a") == 10


# Good: with a capacity of 1, each new key replaces the previous one
def test_capacity_one_keeps_only_the_last_key():
    cache = LRUCache(1)
    cache.put("a", 1)
    cache.put("b", 2)

    assert cache.get("a") is None
    assert cache.get("b") == 2


# Good: a zero capacity is rejected
def test_capacity_zero_is_rejected():
    with pytest.raises(ValueError):
        LRUCache(0)
