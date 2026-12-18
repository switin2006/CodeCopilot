import random

import pytest

from search import find_first, find_last


def brute_first(items, target):
    return items.index(target) if target in items else -1


def brute_last(items, target):
    return len(items) - 1 - items[::-1].index(target) if target in items else -1


@pytest.mark.parametrize("items, target, first, last", [
    ([], 3, -1, -1),
    ([3], 3, 0, 0),
    ([1, 2, 2, 2, 3], 2, 1, 3),
    ([1, 1, 1, 1], 1, 0, 3),
    ([1, 3, 5, 7], 4, -1, -1),
    ([1, 3, 5, 7], 0, -1, -1),
    ([1, 3, 5, 7], 8, -1, -1),
    ([1, 3, 5, 7], 7, 3, 3),
    ([1, 3, 5, 7], 1, 0, 0),
])
def test_examples(items, target, first, last):
    assert find_first(items, target) == first
    assert find_last(items, target) == last


def test_random_lists():
    rng = random.Random(1234)
    for _ in range(500):
        items = sorted(rng.randint(0, 15) for _ in range(rng.randint(0, 25)))
        target = rng.randint(-1, 16)
        assert find_first(items, target) == brute_first(items, target), (items, target)
        assert find_last(items, target) == brute_last(items, target), (items, target)
