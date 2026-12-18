import pytest

from textutils import slugify


@pytest.mark.parametrize("text, expected", [
    ("Hello World", "hello-world"),
    ("Hello,  World!", "hello-world"),
    ("  --Leading and trailing--  ", "leading-and-trailing"),
    ("snake_case_title", "snake-case-title"),
    ("Version 2.0 Released", "version-2-0-released"),
    ("Café Crème", "cafe-creme"),
    ("Ünïcödé Tëxt", "unicode-text"),
    ("already-a-slug", "already-a-slug"),
    ("MiXeD CaSe", "mixed-case"),
])
def test_slugify(text, expected):
    assert slugify(text) == expected


@pytest.mark.parametrize("text", ["", "   ", "!!!", "---"])
def test_nothing_left(text):
    assert slugify(text) == ""
