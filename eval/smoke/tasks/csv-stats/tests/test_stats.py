import pytest

from stats import column_stats


def test_docstring_example():
    result = column_stats("name,age,score\nann,31,9.5\nbob,,7\n")
    assert result == {
        "age": {"count": 1, "min": 31.0, "max": 31.0, "mean": 31.0},
        "score": {"count": 2, "min": 7.0, "max": 9.5, "mean": 8.25},
    }


def test_non_numeric_column_left_out():
    result = column_stats("city,temp\nOslo,3\nRome,18\nLima,n/a\n")
    assert result == {}


def test_mixed_columns():
    text = "id,label,value\n1,a,10\n2,b,-4\n3,c,2.5\n"
    result = column_stats(text)
    assert set(result) == {"id", "value"}
    assert result["id"] == {"count": 3, "min": 1.0, "max": 3.0, "mean": 2.0}
    assert result["value"]["mean"] == pytest.approx(8.5 / 3)
    assert result["value"]["min"] == -4.0


def test_quoted_fields():
    text = 'name,price\n"Smith, John",12.5\n"Doe, Jane","7.5"\n'
    assert column_stats(text) == {"price": {"count": 2, "min": 7.5, "max": 12.5, "mean": 10.0}}


def test_blank_and_short_rows():
    text = "a,b,c\n1, ,3\n  ,2\n5\n"
    result = column_stats(text)
    assert result["a"] == {"count": 2, "min": 1.0, "max": 5.0, "mean": 3.0}
    assert result["b"] == {"count": 1, "min": 2.0, "max": 2.0, "mean": 2.0}
    assert result["c"] == {"count": 1, "min": 3.0, "max": 3.0, "mean": 3.0}


def test_all_blank_column_left_out():
    assert column_stats("x,y\n1,\n2,\n") == {"x": {"count": 2, "min": 1.0, "max": 2.0, "mean": 1.5}}


def test_values_with_spaces():
    assert column_stats("n\n 4 \n 6\n")["n"]["mean"] == 5.0


def test_types_are_float():
    result = column_stats("n\n1\n2\n")["n"]
    assert all(type(result[k]) is float for k in ("min", "max", "mean"))
    assert type(result["count"]) is int


@pytest.mark.parametrize("text", ["", "a,b,c\n", "a,b\n"])
def test_empty(text):
    assert column_stats(text) == {}
