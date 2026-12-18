import copy

import pytest

from matrix import identity, multiply, transpose


def test_identity():
    assert identity(3) == [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
    assert identity(1) == [[1]]
    assert identity(0) == []
    with pytest.raises(ValueError):
        identity(-1)


def test_transpose():
    assert transpose([[1, 2, 3], [4, 5, 6]]) == [[1, 4], [2, 5], [3, 6]]
    assert transpose([[7]]) == [[7]]
    assert transpose([[1, 2, 3]]) == [[1], [2], [3]]
    assert transpose([]) == []


def test_multiply():
    a = [[1, 2], [3, 4]]
    b = [[5, 6], [7, 8]]
    assert multiply(a, b) == [[19, 22], [43, 50]]
    assert multiply([[1, 2, 3]], [[4], [5], [6]]) == [[32]]
    assert multiply([[4], [5]], [[1, 2]]) == [[4, 8], [5, 10]]


def test_multiply_by_identity():
    m = [[2, -1, 0.5], [3, 3, 3]]
    assert multiply(m, identity(3)) == m
    assert multiply(identity(2), m) == m


def test_dimension_mismatch():
    with pytest.raises(ValueError):
        multiply([[1, 2]], [[1, 2]])


@pytest.mark.parametrize("bad", [[[1, 2], [3]], [[]], [[1], []]])
def test_ragged_or_empty_rows(bad):
    with pytest.raises(ValueError):
        transpose(bad)
    with pytest.raises(ValueError):
        multiply(bad, [[1]])
    with pytest.raises(ValueError):
        multiply([[1]], bad)


def test_inputs_untouched_and_not_shared():
    a = [[1, 2], [3, 4]]
    before = copy.deepcopy(a)
    t = transpose(transpose(a))
    p = multiply(a, identity(2))
    assert a == before
    t[0][0] = 99
    p[1][1] = 99
    assert a == before
