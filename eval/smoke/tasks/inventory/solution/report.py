def low_stock(inventory, threshold):
    """Names of items with fewer than `threshold` units, sorted by name."""
    return sorted(name for name in inventory.names() if inventory.count(name) < threshold)


def total_units(inventory):
    """Total number of units across all items."""
    return sum(inventory.count(name) for name in inventory.names())
