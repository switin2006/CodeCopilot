import pytest

from inventory import Inventory
from report import low_stock, total_units


def make():
    inv = Inventory()
    inv.add("pear", 5)
    inv.add("apple", 2)
    inv.add("fig", 9)
    return inv


def test_add_and_count():
    inv = make()
    inv.add("apple")
    assert inv.count("apple") == 3
    assert inv.count("missing") == 0


def test_partial_remove():
    inv = make()
    inv.remove("pear", 3)
    assert inv.count("pear") == 2
    assert "pear" in inv.names()


def test_removing_all_units_drops_item():
    inv = make()
    inv.remove("apple", 2)
    assert inv.count("apple") == 0
    assert "apple" not in inv.names()


def test_remove_too_many_raises_and_keeps_stock():
    inv = make()
    with pytest.raises(ValueError):
        inv.remove("apple", 3)
    assert inv.count("apple") == 2


def test_remove_unknown_item():
    inv = make()
    with pytest.raises(KeyError):
        inv.remove("kiwi")
    assert "kiwi" not in inv.names()


@pytest.mark.parametrize("count", [0, -1, -10])
def test_non_positive_counts(count):
    inv = make()
    with pytest.raises(ValueError):
        inv.add("apple", count)
    with pytest.raises(ValueError):
        inv.remove("apple", count)
    assert inv.count("apple") == 2


def test_low_stock_sorted():
    inv = Inventory()
    for name, count in [("zucchini", 1), ("melon", 8), ("beet", 2), ("carrot", 3)]:
        inv.add(name, count)
    assert low_stock(inv, 4) == ["beet", "carrot", "zucchini"]


def test_low_stock_after_selling_out():
    inv = make()
    inv.remove("apple", 2)
    assert low_stock(inv, 6) == ["pear"]
    assert total_units(inv) == 14
