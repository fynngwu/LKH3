"""Shared mathematical toolkit for the TSP research programme (owner: toolsmith).

Public modules
--------------
tourio     instance -> int64 distance matrix, tour IO, canonical order, edge sets
exact      Held-Karp exact DP, brute force, all-optimal-tour enumeration
altstruct  symmetric-difference / alternating-trail structure of two tours
lpmatrix   LP construction of distance matrices with prescribed local-optimum
selftest   ``.venv/bin/python -m tsp.mathtools.selftest``

All modules are standalone-runnable (``python -m tsp.mathtools.<mod> --help``
where a CLI exists) and document complexity/limits in their docstrings.  See
``tsp/mathtools/README.md`` for the API contract.
"""

__all__ = ["tourio", "exact", "altstruct", "lpmatrix", "local", "enumerate", "dual", "selftest"]
