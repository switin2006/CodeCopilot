import copy

from flatten import flatten


def test_simple():
    assert flatten({"a": {"b": 1}, "c": 2}) == {"a.b": 1, "c": 2}


def test_calls_are_independent():
    flatten({"x": 1})
    assert flatten({"y": 2}) == {"y": 2}


def test_deep_nesting():
    data = {"a": {"b": {"c": {"d": 1}}, "e": 2}}
    assert flatten(data) == {"a.b.c.d": 1, "a.e": 2}


def test_custom_separator():
    assert flatten({"a": {"b": {"c": 1}}}, sep="/") == {"a/b/c": 1}


def test_non_string_keys():
    assert flatten({1: {2: "x"}, (3, 4): 5}) == {"1.2": "x", "(3, 4)": 5}


def test_empty_nested_dict_kept():
    assert flatten({"a": {}, "b": {"c": {}}}) == {"a": {}, "b.c": {}}


def test_lists_kept_as_values():
    assert flatten({"a": {"b": [1, {"c": 2}]}}) == {"a.b": [1, {"c": 2}]}


def test_empty_input():
    assert flatten({}) == {}


def test_input_not_modified():
    data = {"a": {"b": {"c": 1}}, "d": [1, 2]}
    before = copy.deepcopy(data)
    flatten(data)
    assert data == before
