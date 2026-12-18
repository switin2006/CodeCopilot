# Fix `flatten`

`flatten()` in `flatten.py` turns nested dicts into a flat dict with joined keys:

```python
>>> flatten({"a": {"b": 1}, "c": 2})
{'a.b': 1, 'c': 2}
```

It has several problems:

1. Results leak between calls: keys from an earlier call show up in the next one.
2. Keys nested more than two levels deep lose part of their prefix. `{"a": {"b": {"c": 1}}}` should give `{"a.b.c": 1}`.
3. Non-string keys crash it. Keys should be converted with `str()`, so `{1: {2: "x"}}` gives `{"1.2": "x"}`.
4. An empty nested dict disappears. It should be kept as a value: `{"a": {}}` gives `{"a": {}}`.

Lists and other values are kept as they are, and the `sep` argument still controls the separator. The input must not be modified. Keep the function name; the `result` parameter may be removed.
