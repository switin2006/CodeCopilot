# Fix `merge_intervals`

`merge_intervals()` in `intervals.py` should merge overlapping `[start, end]` intervals and return them as a new list of `[start, end]` lists, sorted by start.

It works on the example in its docstring, but users report wrong results:

- `merge_intervals([[5, 8], [1, 6]])` does not merge, because the input isn't sorted.
- `merge_intervals([[1, 10], [2, 3]])` returns `[[1, 3]]`, losing most of the first interval.
- Intervals that only touch, like `[1, 2]` and `[2, 3]`, should merge into `[1, 3]`.

The function must also accept tuples as input and must not modify the list it is given. Keep the function name and signature.
