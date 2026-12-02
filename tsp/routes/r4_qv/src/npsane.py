"""Workarounds for the numpy defects found in this environment (2026-12-02).

Verified defects (numpy 2.5.5 in the repository .venv):
  D1  boolean masks autocast to 0/1 inside arithmetic: `(cond * A)` is 0;
      `np.sum(bool_array)` returns a float count; `a @ b` (matmul) returns the
      same value for every output row.
  D2  `np.where(cond, x, y)` with cond of a different (broadcastable) shape
      broadcasts the *value* operands against cond instead of the reverse.
  D3  `np.argmax(arr, axis=k)` and `np.take_along_axis` with an index array
      whose axis length differs from the target axis return degenerate values.
  D4  `np.broadcast_to` / `np.broadcast_arrays` / `np.select` with mixed shapes
      raise for shapes that are legitimately broadcastable.
Working: same-shape `np.where`, same-shape `np.select`, explicit fancy-index
gathers whose index rows match the target axis length, reductions, sorting,
`np.searchsorted`, `np.diff`, `np.unique`.

Everything here is implemented so that its result can be validated by an
independent check (see `selftest.py`).
"""
from __future__ import annotations

import numpy as np


def ifelse(cond, x, y):
    """Elementwise cond ? x : y with identical shapes (D2-safe)."""
    cond = np.asarray(cond)
    x = np.asarray(x)
    y = np.asarray(y)
    if cond.shape != x.shape or x.shape != y.shape:
        raise ValueError(f"ifelse needs identical shapes, got {cond.shape}, {x.shape}, {y.shape}")
    return cond * x + (~cond) * y


def first_true(mask):
    """Column index of the first True of every row (-1 if none), D3-safe."""
    m, M = mask.shape
    out = np.full(m, -1, np.int64)
    for k in range(M - 1, -1, -1):
        out = ifelse(mask[:, k], np.full(m, k, np.int64), out)
    return out


def rowsort_key(arr):
    """Lexicographic int64 key of every row of an int array (exact for small n)."""
    b, n = arr.shape
    key = np.zeros(b, np.int64)
    for j in range(n):
        key = key * np.int64(64) + arr[:, j].astype(np.int64)
    return key
