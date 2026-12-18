import copy

import pytest

from deps import CycleError, build_order


def test_example():
    assert build_order({"app": ["lib", "utils"], "lib": ["utils"]}) == ["utils", "lib", "app"]


def test_alphabetical_tie_break():
    assert build_order({"c": [], "a": [], "b": []}) == ["a", "b", "c"]
    assert build_order({"z": ["b", "a"], "y": ["a"]}) == ["a", "b", "y", "z"]


def test_unlisted_dependencies_included():
    assert build_order({"web": ["http", "json"]}) == ["http", "json", "web"]


def test_diamond():
    deps = {"top": ["left", "right"], "left": ["base"], "right": ["base"]}
    assert build_order(deps) == ["base", "left", "right", "top"]


def test_ready_set_updates():
    deps = {"b": ["d"], "c": [], "a": ["c"], "d": []}
    assert build_order(deps) == ["c", "a", "d", "b"]


def test_duplicates_count_once():
    assert build_order({"a": ["b", "b"], "b": []}) == ["b", "a"]


def test_empty():
    assert build_order({}) == []


def test_every_package_after_its_deps():
    deps = {f"p{i}": [f"p{j}" for j in range(i) if (i * j) % 3 == 1] for i in range(30)}
    order = build_order(deps)
    assert sorted(order) == sorted(deps)
    position = {name: i for i, name in enumerate(order)}
    for package, needed in deps.items():
        for dep in needed:
            assert position[dep] < position[package]


@pytest.mark.parametrize("deps", [
    {"a": ["a"]},
    {"a": ["b"], "b": ["a"]},
    {"a": ["b"], "b": ["c"], "c": ["a"], "d": []},
    {"x": ["y"], "y": ["z", "x"]},
])
def test_cycles(deps):
    with pytest.raises(CycleError):
        build_order(deps)


def test_input_not_modified():
    deps = {"app": ["lib"], "lib": []}
    before = copy.deepcopy(deps)
    build_order(deps)
    assert deps == before
