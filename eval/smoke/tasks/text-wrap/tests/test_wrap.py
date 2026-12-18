import pytest

from wrap import wrap


def test_basic():
    assert wrap("the quick brown fox jumps over the lazy dog", 10) == [
        "the quick", "brown fox", "jumps over", "the lazy", "dog",
    ]


def test_exact_fit():
    assert wrap("aaa bbb ccc", 7) == ["aaa bbb", "ccc"]


def test_collapses_whitespace():
    assert wrap("  one\ttwo \n three  ", 20) == ["one two three"]


def test_long_word_split():
    assert wrap("hi abcdefghij ok", 4) == ["hi", "abcd", "efgh", "ij", "ok"]


def test_words_follow_last_piece():
    assert wrap("abcdefg xy z", 5) == ["abcde", "fg xy", "z"]


def test_word_exactly_width():
    assert wrap("abcde fghij", 5) == ["abcde", "fghij"]


def test_paragraphs():
    text = "first para here\n\nsecond one\n  \n\nthird"
    assert wrap(text, 10) == ["first para", "here", "", "second one", "", "third"]


def test_single_newline_is_not_a_paragraph():
    assert wrap("one\ntwo", 20) == ["one two"]


def test_width_one():
    assert wrap("ab c", 1) == ["a", "b", "c"]


@pytest.mark.parametrize("text", ["", "   ", "\n\n\n"])
def test_empty(text):
    assert wrap(text, 5) == []


@pytest.mark.parametrize("width", [0, -3])
def test_bad_width(width):
    with pytest.raises(ValueError):
        wrap("text", width)


def test_lines_never_too_long():
    text = "lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod tempor " * 5
    for width in range(1, 30):
        lines = wrap(text, width)
        assert all(len(line) <= width for line in lines)
        assert "".join(lines).replace(" ", "") == text.replace(" ", "")
