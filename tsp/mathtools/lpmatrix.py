"""lpmatrix — LP construction of distance matrices with prescribed local optima.

Question answered
-----------------
For which ``(n, k)`` is there a symmetric cost matrix ``c`` and a tour ``T`` that
is **k-opt-local** (no tour at 2-opt distance ``≤ k`` is cheaper) yet **not**
globally optimal?  :func:`exists_matrix_making_tour_local` builds the best such
matrix by a single LP, or proves none exists.

Why one LP per ``(n, k)`` is exhaustive
---------------------------------------
All tours on ``n`` labelled vertices are relabelling-equivalent, and the
constraints ``c(T') − c(T) ≥ 0`` and the normalisation are invariant under
relabelling, so fixing ``T = (0, 1, …, n−1)`` loses no generality: any
counterexample ``(c, T)`` maps to an equivalent one with this ``T`` under the
relabelling that sends ``T`` to the standard tour.  Only the choice of the far
tour ``T*`` varies, and that is enumerated.

The LP (normalisation ``Σ_e c_e = 1``)
--------------------------------------
::

    maximise  δ
    s.t.      c_e ≥ 0                                  (non-negativity)
              c(T') − c(T) ≥ 0     for all T' with 0 < |T \\ T'| ≤ k
              c(T)  − c(T*) ≥ δ    for the specific far tour T*  (|T \\ T*| > k)
              Σ_e c_e = 1                              (EQUALITY normalisation)
              c_ab − c_ac − c_bc ≤ 0                    (metric mode only)

``δ* > 0``  ⇔  a counterexample exists, and ``δ*`` is the largest achievable
gap in units of total cost.  ``δ* = 0``  ⇔  the constraint system forces
``c(T) = c(T*)`` for the best ``T*``: no counterexample.

Normalisation: equality vs slack (READ BEFORE COMPARING TABLES)
---------------------------------------------------------------
* this module (and ``research/routes/MA/exactlp.py``): ``Σ_e c_e = 1``;
* the Lead's validated ``research/audits/artifacts-v2/ext1-lp-thresholds.py``:
  ``Σ_e c_e ≤ 1`` (slack).

The two give the **same** ``δ*`` whenever a witness exists: if ``Σ c = s < 1``
witnesses a gap ``δ``, then ``c/s`` satisfies ``Σ = 1`` and every constraint
(they are homogeneous of degree 1) and has gap ``δ/s > δ``; conversely the
equality set is contained in the slack set.  So the equality form never
under-reports.  The *value* is unit-sum-normalised and is **not** comparable to
raw TSPLIB edge weights; to turn it into integer costs multiply by any
``S ≤ 1/δ_min`` and round down consistently, or scale by ``1/δ*`` to get gap 1.

Determinism
-----------
The LP is solved with HiGHS (``scipy.optimize.linprog(method="highs")``).  The
same input gives the same matrix: the far tours are enumerated in a fixed
lexicographic order and the best is kept with a strict ``>``, so ties keep the
earliest.  HiGHS has a deterministic default mode; the exact optimal value may
differ in the last bits between HiGHS versions, so compare with a tolerance.

Complexity
----------
``tours(n)`` is ``(n−1)!/2`` tours and the LP has ``|E| + 1`` variables and
``O(#tours + n³)`` rows.  Practical to ``n = 8`` (``k ≤ 4``) in seconds;
``n = 9`` is minutes.  Memory ``O(#tours · |E|)`` for the constraint matrix.

Public API
----------
exists_matrix_making_tour_local(n, k, metric=False, extra_rows=None, ...)
        -> LPResult(delta_star, matrix, witness, far_tour, feasible, n, k, metric)
lp_optimal_tours(n, k, metric=False, ...)     -> list of (delta*, far_tour)
tours(n)                                      -> list of canonical tours
tour_vectors(n)                               -> (tours, matrix of 0/1 rows)
verify_witness(matrix, k, metric=False, tol)  -> dict  (independent re-check)
"""

from __future__ import annotations

import itertools
import sys
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

_ROOT = Path(__file__).resolve().parents[2]
if str(_ROOT) not in sys.path:                              # allow standalone execution
    sys.path.insert(0, str(_ROOT))

from tsp.mathtools import tourio  # noqa: E402

__all__ = [
    "LPResult", "exists_matrix_making_tour_local", "lp_optimal_tours", "tours",
    "tour_vectors", "verify_witness", "build_lp",
]

DEFAULT_TOL = 1e-9


@dataclass
class LPResult:
    """Outcome of the LP for one ``(n, k, metric)``.

    ``delta_star``  optimal gap in unit-sum units (``≤ 0`` means no
                    counterexample); ``None`` if no far tour exists.
    ``matrix``      ``(n, n)`` float matrix attaining ``delta_star`` (or ``None``).
    ``witness``     the local tour ``T`` (always ``list(range(n))``).
    ``far_tour``    the tour ``T*`` the LP used (or ``None``).
    ``feasible``    True iff the LP was feasible for at least one ``T*``.
    ``normalisation`` "sum_eq_1".
    """
    delta_star: float | None
    matrix: np.ndarray | None
    witness: list[int]
    far_tour: list[int] | None
    feasible: bool
    n: int
    k: int
    metric: bool
    normalisation: str = "sum_eq_1"
    n_close: int = 0
    n_far: int = 0
    notes: str = ""

    @property
    def counterexample_exists(self) -> bool:
        return self.delta_star is not None and self.delta_star > DEFAULT_TOL


# ---------------------------------------------------------------------------
# tour enumeration and 0/1 vectors
# ---------------------------------------------------------------------------

def tours(n: int) -> list[list[int]]:
    """All distinct tours on ``n`` vertices, canonical, lexicographic.  O((n-1)!/2 · n)."""
    if n < 3:
        raise ValueError("n < 3")
    out = [(0,) + p for p in itertools.permutations(range(1, n)) if p[0] < p[-1]]
    return [list(t) for t in out]


def edge_index(n: int) -> dict[tuple[int, int], int]:
    """Map ``(i, j)`` with ``i < j`` to its column index; ``|E| = n(n-1)/2``."""
    idx = {}
    for i in range(n):
        for j in range(i + 1, n):
            idx[(i, j)] = len(idx)
    return idx


def tour_vectors(n: int):
    """``(tours, V)`` with ``V[t, e] = 1`` iff tour ``t`` uses edge ``e``.  O(#tours · n)."""
    ts = tours(n)
    idx = edge_index(n)
    V = np.zeros((len(ts), len(idx)), dtype=np.float64)
    for r, t in enumerate(ts):
        for i in range(n):
            a, b = t[i], t[(i + 1) % n]
            V[r, idx[(min(a, b), max(a, b))]] = 1.0
    return ts, V


def _split(ts, V, k: int, min_dist: int | None = None):
    """Split tour rows by 2-opt distance to row 0 (the standard tour).

    Returns ``(close, far)`` row indices: ``close`` = ``0 < dist ≤ k``,
    ``far`` = ``dist ≥ max(k+1, min_dist)``.
    """
    vT = V[0]
    # |T \ T'| counts only edges of T absent from T': clip the signed difference
    dist = np.rint(np.clip(vT[None, :] - V, 0.0, None).sum(axis=1)).astype(int)
    lo = k + 1 if min_dist is None else max(min_dist, k + 1)
    close = [r for r in range(1, len(ts)) if 0 < dist[r] <= k]
    far = [r for r in range(1, len(ts)) if dist[r] >= lo]
    return close, far, dist


def _metric_rows(n: int, idx: dict, m: int) -> np.ndarray:
    """Rows of ``c_ab − c_ac − c_bc ≤ 0`` for every unordered triple ``{a,b,c}``.

    Three rows per triple (one per choice of the "long" side), which is the
    complete set of triangle inequalities for that triple.  O(n³) rows.
    """
    rows = []
    for a in range(n):
        for b in range(a + 1, n):
            for c in range(b + 1, n):
                pairs = [(a, b, c), (a, c, b), (b, c, a)]   # (long, short, short)
                for long_, s1, s2 in pairs:
                    r = np.zeros(m)
                    r[idx[(min(long_, s1), max(long_, s1))]] += 1.0
                    r[idx[(min(long_, s2), max(long_, s2))]] -= 1.0
                    r[idx[(min(s1, s2), max(s1, s2))]] -= 1.0
                    rows.append(r)
    return np.array(rows) if rows else np.zeros((0, m))


# ---------------------------------------------------------------------------
# the LP
# ---------------------------------------------------------------------------

def build_lp(n: int, k: int, far_row_index: int, metric: bool = False, extra_rows=None):
    """Assemble the constraint system for one far tour.  Returns ``(A_ub, b_ub, A_eq, b_eq, c)``.

    Variables are ``[c_e for e in E] + [δ]`` (the last column is the gap).
    ``extra_rows`` is an optional callable ``(n, idx, m) -> (A, b)`` adding
    further linear constraints on ``c`` (same variable order, ``m`` columns).
    """
    ts, V = tour_vectors(n)
    idx = edge_index(n)
    m = len(idx)
    vT = V[0]
    close, _, _ = _split(ts, V, k)
    # c(T') - c(T) >= 0  <=>  (vT - vT') · c >= 0
    A0 = np.zeros((len(close), m + 1))
    if close:
        A0[:, :m] = vT[None, :] - V[close, :]
    A_ub = [A0]
    b_ub = [np.zeros(len(close))]
    if metric:
        M = np.zeros((0, m + 1))
        Mr = _metric_rows(n, idx, m)
        M = np.hstack([Mr, np.zeros((Mr.shape[0], 1))])
        A_ub.append(M)
        b_ub.append(np.zeros(M.shape[0]))
    if extra_rows is not None:
        X, xb = extra_rows(n, idx, m)
        X = np.asarray(X, dtype=np.float64)
        A_ub.append(np.hstack([X, np.zeros((X.shape[0], 1))]))
        b_ub.append(np.asarray(xb, dtype=np.float64))
    A_eq = np.concatenate([np.ones(m), [0.0]])[None, :]    # Σ c_e = 1
    b_eq = np.array([1.0])
    # c(T) - c(T*) >= δ   <=>   -(vT - vT*)·c + δ <= 0
    far_row = np.zeros((1, m + 1))
    far_row[0, :m] = -(vT - V[far_row_index])
    far_row[0, m] = 1.0
    # δ is bounded above by c(T) <= n·max_e c_e <= n·Σ c_e = n; HiGHS cannot
    # see that chain (it is fine to state it explicitly, the bound is never
    # attained by an optimum because δ* <= n - min cost edge).
    bound_row = np.zeros((1, m + 1))
    bound_row[0, m] = 1.0                                  # δ ≤ n
    A_ub = np.vstack(list(A_ub) + [far_row, bound_row])
    b_ub = np.concatenate(list(b_ub) + [np.zeros(1), float(n) * np.ones(1)])
    obj = np.concatenate([np.zeros(m), [-1.0]])            # maximise δ
    return (A_ub, b_ub, A_eq, b_eq, obj)


def lp_optimal_tours(n: int, k: int, metric: bool = False, min_dist: int | None = None,
                     budget: int | None = None):
    """Run the LP against every far tour; returns ``(best_result, list_of_far_rows)``.

    ``min_dist`` optionally restricts far tours to ``|T \\ T*| ≥ min_dist``
    (default ``k + 1``).  ``budget`` caps the number of far tours attempted.
    """
    from scipy.optimize import linprog

    ts, V = tour_vectors(n)
    idx = edge_index(n)
    m = len(idx)
    close, far, _d = _split(ts, V, k, min_dist)
    best = {"delta": -np.inf, "c": None, "r": None}
    for r in (far[:budget] if budget else far):
        A_ub, b_ub, A_eq, b_eq, obj = build_lp(n, k, r, metric)
        res = linprog(obj, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=b_eq,
                      bounds=[(0, None)] * m + [(None, None)], method="highs")
        if not res.success:
            continue
        if res.x[m] > best["delta"] + 1e-12:
            best = {"delta": float(res.x[m]), "c": res.x[:m].copy(), "r": r}
    return best, far


def exists_matrix_making_tour_local(n: int, k: int, metric: bool = False,
                                    extra_rows=None, min_dist: int | None = None,
                                    budget: int | None = None) -> LPResult:
    """Is there a matrix on which the standard tour is k-opt-local but not optimal?

    Parameters
    ----------
    n : number of cities (``4 ≤ n ≤ 9`` practical).
    k : the neighbourhood radius: ``T'`` is a neighbour iff
        ``0 < |T \\ T'| ≤ k`` (2-opt distance; 2 for a 2-opt move, 3 for 3-opt, …).
    metric : add the triangle inequalities ``c_ab ≤ c_ac + c_bc``.
    extra_rows : optional ``(n, idx, m) -> (A, b)`` adding ``A c ≤ b`` constraints.
    min_dist : minimum ``|T \\ T*|`` for the far tour (default ``k+1``).
    budget : cap on the number of far tours solved (default: all).

    Returns :class:`LPResult`; ``.counterexample_exists`` is the verdict.
    ``δ*`` is normalised to ``Σ_e c_e = 1`` — see the module docstring on why
    that is comparable with the Lead's ``Σ ≤ 1`` tables and how to rescale.
    """
    from scipy.optimize import linprog

    if n < 4 or n > 9:
        raise ValueError("n must be 4..9")
    if k < 1:
        raise ValueError("k >= 1")
    ts, V = tour_vectors(n)
    idx = edge_index(n)
    m = len(idx)
    vT = V[0]
    close, far, _d = _split(ts, V, k, min_dist)
    if not far:
        return LPResult(None, None, list(range(n)), None, False, n, k, metric,
                        n_close=len(close), n_far=0,
                        notes="no far tour: the neighbourhood is the whole tour space")
    best = {"delta": -np.inf, "c": None, "r": None}
    for r in (far[:budget] if budget else far):
        A_ub, b_ub, A_eq, b_eq, obj = build_lp(n, k, r, metric, extra_rows)
        res = linprog(obj, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=b_eq,
                      bounds=[(0, None)] * m + [(None, None)], method="highs")
        if not res.success:
            continue
        if res.x[m] > best["delta"] + 1e-12:
            best = {"delta": float(res.x[m]), "c": res.x[:m].copy(), "r": r}
            best["x"] = res.x
    if best["c"] is None:
        return LPResult(float("-inf"), None, list(range(n)), None, False, n, k, metric,
                        n_close=len(close), n_far=len(far),
                        notes="infeasible for every far tour (e.g. metric + k >= 2 "
                              "may be impossible): no counterexample")
    C = np.zeros((n, n))
    for (i, j), e in idx.items():
        C[i, j] = C[j, i] = best["c"][e]
    return LPResult(best["delta"], C, list(range(n)), ts[best["r"]], True, n, k, metric,
                    n_close=len(close), n_far=len(far))


# ---------------------------------------------------------------------------
# independent verification
# ---------------------------------------------------------------------------

def verify_witness(matrix, k: int, metric: bool = False, tol: float = 1e-7) -> dict:
    """Independently re-check a witness matrix by **brute force over all tours**.

    Returns ``{"local": bool, "optimal": bool, "gap": float, "costT": float,
    "best_cost": float, "worst_neighbour_delta": float, "n_tours": int,
    "metric_ok": bool, "improving_neighbours": int}``.
    ``local`` means no neighbour (``0 < |T\\T'| ≤ k``) is cheaper than ``T``.
    """
    from tsp.mathtools import altstruct
    D = np.asarray(matrix, dtype=np.float64)
    n = D.shape[0]
    T = list(range(n))
    ET = tourio.edges(T)
    costT = sum(D[T[i]][T[(i + 1) % n]] for i in range(n))
    best, worst_delta, n_imp = np.inf, np.inf, 0
    allt = tours(n)
    for t in allt:
        c = sum(D[t[i]][t[(i + 1) % n]] for i in range(n))
        best = min(best, c)
        d = len(ET - tourio.edges(t))
        if 0 < d <= k:
            delta = c - costT
            worst_delta = min(worst_delta, delta)
            if delta < -tol:
                n_imp += 1
    metric_ok = True
    if metric:
        for a in range(n):
            for b in range(n):
                for c in range(n):
                    if len({a, b, c}) == 3 and D[a][b] > D[a][c] + D[c][b] + 1e-9:
                        metric_ok = False
    return {
        "local": bool(worst_delta > -tol),
        "optimal": bool(costT <= best + tol),
        "gap": float(best == costT and 0.0 or (costT - best)),
        "costT": float(costT),
        "best_cost": float(best),
        "worst_neighbour_delta": float(worst_delta),
        "n_tours": int(len(allt)),
        "metric_ok": bool(metric_ok),
        "improving_neighbours": n_imp,
    }


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def _main(argv: list[str]) -> int:
    import argparse
    import json
    ap = argparse.ArgumentParser(description="LP thresholds: k-opt-local but non-optimal matrices")
    ap.add_argument("--n", type=int, nargs="+", default=[5, 6])
    ap.add_argument("--k", type=int, nargs="+", default=[2, 3])
    ap.add_argument("--metric", action="store_true")
    ap.add_argument("--verify", action="store_true", help="brute-force verify the witness")
    a = ap.parse_args(argv)
    out = []
    for n in a.n:
        for k in a.k:
            r = exists_matrix_making_tour_local(n, k, metric=a.metric)
            row = {"n": n, "k": k, "metric": a.metric, "delta_star": r.delta_star,
                   "counterexample": r.counterexample_exists,
                   "far_tour": r.far_tour, "normalisation": r.normalisation}
            if a.verify and r.matrix is not None:
                row["verification"] = verify_witness(r.matrix, k, a.metric)
            out.append(row)
            print(json.dumps(row, default=float))
    return 0


if __name__ == "__main__":
    raise SystemExit(_main(sys.argv[1:]))
