# Implement `column_stats`

Implement `column_stats(csv_text)` in `stats.py`. It takes the text of a CSV file whose first row is a header, and returns statistics for each **numeric** column:

```python
>>> column_stats("name,age,score\nann,31,9.5\nbob,,7\n")
{'age': {'count': 1, 'min': 31.0, 'max': 31.0, 'mean': 31.0},
 'score': {'count': 2, 'min': 7.0, 'max': 9.5, 'mean': 8.25}}
```

Rules:

- Values are parsed with standard CSV rules, so quoted fields containing commas work.
- Blank values (empty or only spaces) and missing values in short rows are skipped.
- A column is numeric if it has at least one non-blank value and every non-blank value parses as a float. Other columns are left out.
- `min`, `max` and `mean` are floats. `count` is the number of values used.
- Empty input, or a header with no data rows, returns `{}`.

Keep the function name and signature.
