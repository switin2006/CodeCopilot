# Make `parse_duration` strict and add days

`parse_duration()` in `duration.py` turns strings like `"1h30m"` into seconds. It silently ignores anything it doesn't understand, so typos turn into wrong numbers:

```python
>>> parse_duration("banana")
0
>>> parse_duration("1h 30x")
3600
```

Change it so that:

- It supports days: `"2d"` is `172800`.
- Parts may be separated by spaces: `"1h 30m"` and `"1h30m"` both give `5400`.
- Units must appear in the order `d`, `h`, `m`, `s`, and each at most once. Any part may be left out.
- Anything else raises `ValueError`: an empty or blank string, unknown units, a number with no unit, repeated units, units out of order, or stray characters.

Keep the function name and signature.
