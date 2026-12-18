def _shape(m):
    if not m:
        return 0, 0
    width = len(m[0])
    if width == 0 or any(len(row) != width for row in m):
        raise ValueError("matrix rows must be non-empty and the same length")
    return len(m), width


def identity(n):
    """The n x n identity matrix."""
    if n < 0:
        raise ValueError("n must not be negative")
    return [[1 if i == j else 0 for j in range(n)] for i in range(n)]


def transpose(m):
    """Swap rows and columns."""
    rows, cols = _shape(m)
    return [[m[r][c] for r in range(rows)] for c in range(cols)]


def multiply(a, b):
    """Matrix product a x b."""
    a_rows, a_cols = _shape(a)
    b_rows, b_cols = _shape(b)
    if a_cols != b_rows:
        raise ValueError(f"cannot multiply {a_rows}x{a_cols} by {b_rows}x{b_cols}")
    return [[sum(a[i][k] * b[k][j] for k in range(a_cols)) for j in range(b_cols)] for i in range(a_rows)]
