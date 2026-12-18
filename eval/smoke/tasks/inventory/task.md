# Fix stock handling in the inventory

`Inventory` in `inventory.py` tracks how many units of each item are in stock, and `report.py` builds reports from it. Several bugs have been reported:

1. Removing every unit of an item leaves it listed with a count of 0. An item with no units should disappear from `names()`.
2. Removing more units than are in stock makes the count negative. It should raise `ValueError` and leave the inventory unchanged.
3. Removing an item that isn't in stock at all should raise `KeyError`.
4. `add()` and `remove()` accept zero or negative counts. Both should raise `ValueError` unless the count is a positive integer.
5. `low_stock()` in `report.py` should return names sorted alphabetically, but the order is random.

Keep the existing class, method and function names and signatures.
