from collections import OrderedDict
from typing import Any


# Good: OrderedDict combines a hash table and the order of use
class LRUCache:
    # Good: an invalid capacity is rejected at construction
    def __init__(self, capacity: int) -> None:
        if capacity <= 0:
            raise ValueError("capacity must be positive")
        self._capacity = capacity
        self._items: OrderedDict[str, Any] = OrderedDict()

    # Good: reading a key moves it to the end of the list, as the most recent
    def get(self, key: str) -> Any | None:
        if key not in self._items:
            return None
        self._items.move_to_end(key)
        return self._items[key]

    # Good: writing moves the key to the end of the list, then evicts the oldest if needed
    def put(self, key: str, value: Any) -> None:
        if key in self._items:
            self._items.move_to_end(key)
        self._items[key] = value
        if len(self._items) > self._capacity:
            self._items.popitem(last=False)
