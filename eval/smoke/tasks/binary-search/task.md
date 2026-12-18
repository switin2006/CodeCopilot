# Fix `find_first` and `find_last`

`search.py` has two binary-search helpers for sorted lists that may contain duplicates:

- `find_first(items, target)` should return the index of the **first** occurrence of `target`, or `-1` if it isn't there.
- `find_last(items, target)` should return the index of the **last** occurrence, or `-1`.

Both sometimes return the index of a different occurrence, and sometimes return `-1` for values that are in the list. Fix them so they are correct for every sorted list, including an empty one, and still run in O(log n). Keep the function names and signatures.
