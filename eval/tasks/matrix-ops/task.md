# Implement basic matrix operations

`matrix.py` has three empty functions. Matrices are lists of rows, each row a list of numbers. Implement:

- `identity(n)`: the `n` × `n` identity matrix. `identity(0)` is `[]`. Raise `ValueError` for negative `n`.
- `transpose(m)`: rows become columns. `transpose([])` is `[]`.
- `multiply(a, b)`: the matrix product. Raise `ValueError` if the number of columns of `a` doesn't equal the number of rows of `b`.

`transpose` and `multiply` must raise `ValueError` for ragged matrices, where rows have different lengths, and for a non-empty matrix with an empty row. They must never modify their inputs, and the result must not share row lists with the input. Keep the function names and signatures.
