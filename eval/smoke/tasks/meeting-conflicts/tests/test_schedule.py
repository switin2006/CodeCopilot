import pytest

from meetings import Meeting
from schedule import find_conflicts


def m(title, start, end):
    return Meeting(title, start, end)


def test_simple_overlap():
    assert find_conflicts([m("a", 540, 600), m("b", 570, 630)]) == [("a", "b")]


def test_back_to_back_is_fine():
    assert find_conflicts([m("a", 540, 600), m("b", 600, 660)]) == []


def test_unsorted_input():
    meetings = [m("late", 700, 760), m("early", 540, 720)]
    assert find_conflicts(meetings) == [("early", "late")]


def test_non_adjacent_overlaps():
    meetings = [m("long", 540, 720), m("x", 560, 580), m("y", 600, 620), m("z", 700, 800)]
    assert find_conflicts(meetings) == [("long", "x"), ("long", "y"), ("long", "z")]


def test_output_order():
    meetings = [m("c", 600, 700), m("b", 540, 650), m("a", 540, 620), m("d", 690, 720)]
    assert find_conflicts(meetings) == [("a", "b"), ("a", "c"), ("b", "c"), ("c", "d")]


def test_no_meetings():
    assert find_conflicts([]) == []
    assert find_conflicts([m("solo", 0, 30)]) == []


def test_input_not_modified():
    meetings = [m("b", 600, 700), m("a", 540, 650)]
    before = list(meetings)
    find_conflicts(meetings)
    assert meetings == before


@pytest.mark.parametrize("start, end", [(600, 600), (600, 540)])
def test_meeting_must_end_after_start(start, end):
    with pytest.raises(ValueError):
        Meeting("bad", start, end)
