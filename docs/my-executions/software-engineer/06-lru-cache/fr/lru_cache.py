from collections import OrderedDict
from typing import Any


# Bien : OrderedDict combine table de hachage et ordre d'utilisation
class LRUCache:
    # Bien : une capacité invalide est refusée dès la construction
    def __init__(self, capacity: int) -> None:
        if capacity <= 0:
            raise ValueError("capacity must be positive")
        self._capacity = capacity
        self._items: OrderedDict[str, Any] = OrderedDict()

    # Bien : lire une clé la déplace en fin de liste, comme la plus récente
    def get(self, key: str) -> Any | None:
        if key not in self._items:
            return None
        self._items.move_to_end(key)
        return self._items[key]

    # Bien : écrire déplace la clé en fin de liste, puis évince la plus ancienne si besoin
    def put(self, key: str, value: Any) -> None:
        if key in self._items:
            self._items.move_to_end(key)
        self._items[key] = value
        if len(self._items) > self._capacity:
            self._items.popitem(last=False)
