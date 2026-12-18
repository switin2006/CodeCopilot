class Inventory:
    """Units in stock per item name."""

    def __init__(self):
        self._items = {}

    @staticmethod
    def _check_count(count):
        if isinstance(count, bool) or not isinstance(count, int) or count <= 0:
            raise ValueError(f"count must be a positive integer, got {count!r}")

    def add(self, name, count=1):
        self._check_count(count)
        self._items[name] = self._items.get(name, 0) + count

    def remove(self, name, count=1):
        self._check_count(count)
        if name not in self._items:
            raise KeyError(name)
        current = self._items[name]
        if count > current:
            raise ValueError(f"only {current} of {name!r} in stock")
        if count == current:
            del self._items[name]
        else:
            self._items[name] = current - count

    def count(self, name):
        return self._items.get(name, 0)

    def names(self):
        return list(self._items)
