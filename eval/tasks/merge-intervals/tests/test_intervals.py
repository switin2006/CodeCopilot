import copy

import pytest

from intervals import merge_intervals


@pytest.mark.parametrize("given, expected", [
    ([[1, 3], [2, 6], [8, 10], [15, 18]], [[1, 6], [8, 10], [15, 18]]),
    ([[5, 8], [1, 6]], [[1, 8]]),
    ([[1, 10], [2, 3]], [[1, 10]]),
    ([[1, 2], [2, 3]], [[1, 3]]),
    ([[4, 5], [1, 2], [7, 9], [3, 3]], [[1, 2], [3, 3], [4, 5], [7, 9]]),
    ([[1, 4], [0, 0], [2, 2], [0, 5]], [[0, 5]]),
    ([[3, 4]], [[3, 4]]),
    ([], []),
])
def test_merge(given, expected):
    assert merge_intervals(given) == expected


def test_accepts_tuples():
    assert merge_intervals([(6, 7), (1, 3), (2, 4)]) == [[1, 4], [6, 7]]


def test_does_not_modify_input():
    given = [[5, 8], [1, 6], [2, 3]]
    before = copy.deepcopy(given)
    merge_intervals(given)
    assert given == before
