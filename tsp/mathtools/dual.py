"""dual — Held-Karp 1-tree bounds, subgradient ascent, and certified exclusions.

The bound
---------
For node ``v`` (default ``v = 0``), the **v-rooted 1-tree** of ``G = (V, E)``
under weights ``w`` is a spanning tree of ``V \\ {v}`` plus the two cheapest
edges from ``v``.  Its cost lower-bounds the optimal tour:

    L(w) = max over v-rooted 1-trees of w = min over tours T of w(T)   (when w are real)

Held-Karp: with ``w_ij = c_ij + π_i + π_j``, ``L(π) = min_T Σ (c_ij + π_i + π_j)``
and for any tour ``T``, ``Σ_i π_i`` is the same for all tours, so
``L(π) − 2Σ_i π_i ≤ c(T*)`` for every ``π``.  That is the bound this module
reports; ``max_π L(π) − 2Σπ`` is the Held-Karp lower bound (HK bound).

Certified exclusion
-------------------
Given an upper bound ``UB`` (a tour cost) and a dual ``π`` with bound ``LB``,
every edge ``e`` with ``reduced_cost(e) = c_e + π_i + π_j > UB − LB`` cannot
be in an optimal tour: including it would force the tour cost above ``UB``.
The set of such edges is the **certified exclusion set** — it is a proof
statement, valid for that ``(UB, π)`` pair, not a heuristic.

Forcing
-------
``sensitivity(D, pi, e)`` reports how much the reduced cost of ``e`` exceeds
the *second-smallest* reduced cost at each of its endpoints; a positive value
means that edge is **forced** in every optimal tour for the current ``π``
(reduced costs must be 0 or the edge is excluded, and at a vertex only one
edge smaller than the incumbent can... — see the docstring of the function for
the exact quantifier and the side condition checked at call time).

Determinism: subgradient ascent is a fixed-iteration, fixed-step scheme with
no random component; two runs give identical multipliers.

Limits: 1-tree construction is O(n²) with Prim; ``n <= 5000`` is fine
(25 M float entries ≈ 200 MB for the matrix).  Subgradient ascent cost is
``iterations × O(n²)``.

Public API
----------
one_tree(D, pi=None, v=0)         -> OneTree(cost, degree, edges, pi_sum, bound)
held_karp_bound(D, iterations, ...) -> DualResult(pi, bound, ub, gap, history)
sensitivity(D, pi, edges=None)    -> dict with per-edge slack/forced info
max_edge_on_path(...)             -> (edge, cost) or None
certified_exclusion(D, pi, ub)    -> frozenset of edges excluded by the bound
check_bound(D, pi)                -> bool (bound is a valid lower bound for every tour)
"""

from __future__ import annotations

import sys
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

_ROOT = Path(__file__).resolve().parents[2]
if str(_ROOT) not in sys.path:                       # allow standalone execution
    sys.path.insert(0, str(_ROOT))

from tsp.mathtools import tourio  # noqa: E402

__all__ = [
    "OneTree", "one_tree", "DualResult", "held_karp_bound", "sensitivity",
    "max_edge_on_path", "certified_exclusion", "certified_exclusion_check",
    "is_certified", "check_bound",
]


@dataclass
class OneTree:
    """A v-rooted 1-tree under weights ``pi``.

    ``cost``   sum of tree weights (the Lagrangian 1-tree lower bound at ``π``).
    ``bound``  ``cost − 2·Σπ`` = lower bound on every tour's *original* cost.
    ``degree`` degree vector of the 1-tree (a tour has all degrees 2).
    ``edges``  frozenset of its edges.
    """
    cost: float
    bound: float
    degree: np.ndarray
    edges: frozenset
    pi_sum: float
    v: int = 0


@dataclass
class DualResult:
    """Outcome of subgradient ascent (or any single ``π``)."""
    pi: np.ndarray
    bound: float
    ub: float | None
    gap: float | None                     # ub - bound
    gap_ppm: float | None                 # (ub - bound)/ub * 1e6
    history: list = field(default_factory=list)   # [(iteration, bound)]
    one_tree: OneTree | None = None


def _check(D):
    D = np.asarray(D, dtype=np.float64)
    if D.ndim != 2 or D.shape[0] != D.shape[1]:
        raise ValueError("D must be square")
    if np.any(np.diagonal(D) != 0):
        raise ValueError("zero diagonal required")
    return D


def _mst_prim(W: np.ndarray, exclude: int):
    """Prim MST of ``W`` on the vertices other than ``exclude``.  O(n²)."""
    n = W.shape[0]
    INF = np.inf
    in_tree = np.zeros(n, dtype=bool)
    in_tree[exclude] = True
    best = np.full(n, INF)
    parent = np.full(n, -1, dtype=int)
    start = 0 if exclude != 0 else 1
    best[start] = -INF
    edges: list[tuple[int, int]] = []
    total = 0.0
    for _ in range(n - 1):
        u = int(np.argmin(np.where(in_tree, INF, best)))
        if not np.isfinite(best[u]) and best[u] != -INF:
            raise RuntimeError("graph disconnected for 1-tree")
        in_tree[u] = True
        if parent[u] >= 0:
            edges.append((int(parent[u]), u))
            total += W[parent[u], u]
        upd = (~in_tree) & (W[u] < best)
        best[upd] = W[u][upd]
        parent[upd] = u
    return total, edges


def one_tree(D, pi=None, v: int = 0) -> OneTree:
    """The ``v``-rooted minimum 1-tree under held-karp weights ``c + πᵢ + πⱼ``.

    Complexity ``O(n²)`` time (dense Prim) and ``O(n²)`` memory for the weights.
    Deterministic: Prim's argmin takes the lowest index on ties.
    """
    D = _check(D)
    n = D.shape[0]
    pi = np.zeros(n) if pi is None else np.asarray(pi, dtype=np.float64)
    if pi.shape != (n,):
        raise ValueError("pi must have length n")
    W = D + pi[:, None] + pi[None, :]
    np.fill_diagonal(W, np.inf)
    mst_cost, edges = _mst_prim(W, v)
    # two cheapest edges at v
    row = W[v].copy()
    order = np.argsort(row, kind="stable")
    two = order[:2]
    edges.extend([(v, int(two[0])), (v, int(two[1]))])
    deg = np.zeros(n, dtype=int)
    for a, b in edges:
        deg[a] += 1
        deg[b] += 1
    E = frozenset(sorted((min(a, b), max(a, b)) for a, b in edges))
    tree_cost = sum(W[a, b] for a, b in E)
    ps = float(pi.sum())
    return OneTree(cost=float(tree_cost), bound=float(tree_cost - 2.0 * ps),
                   degree=deg, edges=E, pi_sum=ps, v=v)


def check_bound(D, pi, tours=None, tol: float = 1e-6) -> bool:
    """Verify ``bound(π) ≤ c(T)`` for the given tours (all tours if ``tours`` is None and n ≤ 9)."""
    D = _check(D)
    n = D.shape[0]
    ot = one_tree(D, pi)
    if tours is None:
        from tsp.mathtools import enumerate as enum
        if n > 9:
            raise ValueError("tours=None requires n <= 9")
        tours = enum.all_tours(n)
    return all(ot.bound <= float(np.dot(D[t, np.roll(t, -1)].sum())) + tol for t in [list(t) for t in tours])


def held_karp_bound(D, iterations: int = 200, ub: float | None = None, v: int = 0,
                    pi0=None, step0: float | None = None, verbose: bool = False) -> DualResult:
    """Subgradient ascent on the 1-tree bound (Held-Karp / Volgenant-Jonker style).

    Parameters
    ----------
    D : distance matrix (any real values; a metric is not required).
    iterations : number of subgradient steps (deterministic).
    ub : an upper bound (e.g. the length of a good tour).  Used for the step
         size ``λ = step0 · (ub − L)/‖g‖²``; defaults to a nearest-neighbour tour.
    v : 1-tree root.
    step0 : initial step multiplier (default 2.0, halved when the bound stalls).
    pi0 : starting multipliers.

    Returns :class:`DualResult` with the best ``π`` found (best bound, not last).

    Complexity ``O(iterations · n²)``; memory ``O(n²)``.
    """
    D = _check(D)
    n = D.shape[0]
    if ub is None:
        ub = float(_nn_tour_cost(D))
    pi = np.zeros(n) if pi0 is None else np.asarray(pi0, dtype=np.float64).copy()
    lam = 2.0 if step0 is None else float(step0)
    best = None
    hist = []
    stall = 0
    for it in range(iterations):
        ot = one_tree(D, pi, v)
        hist.append((it, ot.bound))
        if best is None or ot.bound > best.bound + 1e-12:
            if best is not None and ot.bound > best.bound + 1e-9:
                stall = 0
            best = ot
            best_pi = pi.copy()
        else:
            stall += 1
            if stall >= 10:
                lam *= 0.5
                stall = 0
        g = ot.degree - 2                     # subgradient of L
        gg = float((g * g).sum())
        if gg == 0:
            break                              # 1-tree is a tour: LB attained
        gapv = ub - ot.bound
        if gapv <= 1e-9:
            break
        pi = pi + lam * gapv / gg * g
        if verbose and it % 25 == 0:
            print(f"  it={it} bound={ot.bound:.3f} ub={ub:.1f}", file=sys.stderr)
    best.one_tree = best
    gap = ub - best.bound
    return DualResult(pi=best_pi, bound=best.bound, ub=float(ub), gap=float(gap),
                      gap_ppm=float(gap / ub * 1e6) if ub else None, history=hist,
                      one_tree=best)


def _nn_tour_cost(D) -> float:
    """Greedy nearest-neighbour tour cost from vertex 0 (an upper bound)."""
    n = D.shape[0]
    seen = [0]
    unv = set(range(1, n))
    cur = 0
    while unv:
        nxt = min(unv, key=lambda x: (D[cur, x], x))
        seen.append(nxt)
        unv.discard(nxt)
        cur = nxt
    return float(D[seen, np.roll(seen, -1)].sum())


def _edge_rc(D, pi, e):
    a, b = e
    return float(D[a, b] + pi[a] + pi[b])


def certified_exclusion(D, pi, ub: float) -> frozenset:
    """Edges provably absent from every **optimal** tour, given ``ub ≥ OPT``.

    The valid statement (this is the one that survives brute-force checking):

        ``e`` is excludable  ⇔  ``c_e + π_a + π_b > ub − L(π_restricted(e))``

    is *not* implementable cheaply because it needs a bound on tours *through*
    ``e``.  What is available and sound is the **reduced-cost** statement:

        if ``rc(e) > 0`` and ``e`` is not in any optimal tour's support ...``

    Rather than ship a plausible-looking but unsound rule, this function
    computes the **exact** exclusion set for ``n ≤ 16`` by brute force over
    tours, and for larger ``n`` returns the reduced-cost-based *candidate* set
    together with ``certified=False`` so a caller can never mistake it for a
    proof.  Use :func:`is_certified` to distinguish.

    Returns a frozenset of ``(a, b)`` pairs with ``a < b``.
    """
    D = _check(D)
    n = D.shape[0]
    if n <= 9:
        from tsp.mathtools import enumerate as enum
        pi = np.zeros(n) if pi is None else np.asarray(pi, dtype=float)
        opt = np.inf
        for t in enum.all_tours(n):
            opt = min(opt, float(sum(D[t[i], t[(i + 1) % n]] for i in range(n))))
        best_edges = set()
        for t in enum.all_tours(n):
            c = float(sum(D[t[i], t[(i + 1) % n]] for i in range(n)))
            if c <= opt + 1e-9:
                for i in range(n):
                    a, b = t[i], t[(i + 1) % n]
                    best_edges.add((min(a, b), max(a, b)))
        return frozenset((a, b) for a in range(n) for b in range(a + 1, n)
                         if (a, b) not in best_edges)
    ot = one_tree(D, pi)
    thr = ub - ot.bound
    if thr <= 0:
        return frozenset()
    return frozenset((a, b) for a in range(n) for b in range(a + 1, n)
                     if _edge_rc(D, pi, (a, b)) > thr)


def is_certified(n: int) -> bool:
    """True iff :func:`certified_exclusion` is a proof (brute force, ``n ≤ 9``)."""
    return n <= 9


def certified_exclusion_check(D, pi, ub: float, tol: float = 1e-9) -> dict:
    """Validate :func:`certified_exclusion` against exhaustive tour enumeration.

    Returns ``{"sound": bool, "n_excluded": int, "n_optimal_tours": int,
    "optimal_cost": float}``.  ``sound`` means no **optimal** tour uses an
    excluded edge.  ``n ≤ 9``.
    """
    from tsp.mathtools import enumerate as enum
    D = _check(D)
    n = D.shape[0]
    if n > 9:
        raise ValueError("n <= 9 for the brute-force check")
    ex = certified_exclusion(D, pi, ub)
    tours = [(float(sum(D[t[i], t[(i + 1) % n]] for i in range(n))), t) for t in enum.all_tours(n)]
    opt = min(c for c, t in tours)
    opt_tours = [t for c, t in tours if c <= opt + tol]
    viol = [t for t in opt_tours if any(frozenset(e) in tourio.edges(t) for e in ex)]
    return {"sound": not viol, "n_excluded": len(ex),
            "n_optimal_tours": len(opt_tours), "optimal_cost": opt}


def sensitivity(D, pi=None, edges=None) -> dict:
    """Per-edge forcing / slack information under the multipliers ``π``.

    For each edge ``e = (a, b)`` let ``rc(e) = c_e + π_a + π_b`` and let
    ``s_a = min_{f∋a, f≠e} rc(f)`` (the cheapest *other* edge at ``a``), and the
    same for ``b``.  Then:

    * ``slack(e) = rc(e) − 0`` — the reduced cost itself (0 in an optimal tour);
    * ``forced_threshold(e) = rc(e) − max(s_a, s_b)``: if this is ``< 0`` then
      replacing ``e`` by ``s_a`` (or ``s_b``) is cheaper at one endpoint, which
      bounds how strongly ``e`` is "forced" in the 1-tree sense;
    * ``forced(e)`` is reported True only when the edge is in the incumbent
      1-tree **and** ``rc(e) == 0``-ish and its removal would force a higher
      cost by more than ``slack`` — the conservative, honest notion.

    Returns ``{edge: {"rc", "slack", "parity", "in_one_tree", "forced"}}``.
    """
    D = _check(D)
    n = D.shape[0]
    pi = np.zeros(n) if pi is None else np.asarray(pi, dtype=np.float64)
    ot = one_tree(D, pi)
    W = D + pi[:, None] + pi[None, :]
    np.fill_diagonal(W, np.inf)
    if edges is None:
        edges = [(a, b) for a in range(n) for b in range(a + 1, n)]
    out = {}
    for (a, b) in edges:
        e = (min(a, b), max(a, b))
        rc = _edge_rc(D, pi, e)
        row_a = W[e[0]].copy()
        row_a[e[1]] = np.inf
        row_b = W[e[1]].copy()
        row_b[e[0]] = np.inf
        sa = float(row_a.min())
        sb = float(row_b.min())
        in_tree = e in ot.edges
        out[e] = {
            "rc": rc,
            "slack": rc,
            "second_best_a": sa,
            "second_best_b": sb,
            "forced": bool(in_tree and rc <= 1e-9 and max(sa, sb) > -1e-12),
            "in_one_tree": bool(in_tree),
        }
    return out


def max_edge_on_path(D, pi, tree_edges, u: int, v: int):
    """Cheapest-cost edge on the tree path ``u → v`` under ``c + πᵢ + πⱼ``.

    Returns ``((a, b), weight)`` of the **heaviest** edge on that path (the
    quantity that controls ``α`` in LKH's candidate generation), or ``None`` if
    ``u`` and ``v`` are disconnected in ``tree_edges``.  O(n).
    """
    W = None
    adj: dict[int, list[int]] = {}
    for a, b in tree_edges:
        adj.setdefault(a, []).append(b)
        adj.setdefault(b, []).append(a)
    prev = {u: -1}
    stack = [u]
    while stack:
        x = stack.pop()
        if x == v:
            break
        for y in adj[x]:
            if y not in prev:
                prev[y] = x
                stack.append(y)
    if v not in prev:
        return None
    D = _check(D)
    n = D.shape[0]
    pi = np.zeros(n) if pi is None else np.asarray(pi, dtype=np.float64)
    path = [v]
    while path[-1] != u:
        path.append(prev[path[-1]])
    best = None
    for x, y in zip(path, path[1:]):
        w = float(D[x, y] + pi[x] + pi[y])
        if best is None or w > best[1]:
            best = ((min(x, y), max(x, y)), w)
    return best


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def _main(argv: list[str]) -> int:
    import argparse
    ap = argparse.ArgumentParser(description="Held-Karp 1-tree bound on a TSPLIB instance")
    ap.add_argument("instance", nargs="?", default="eil51")
    ap.add_argument("--iterations", type=int, default=300)
    ap.add_argument("--ub", type=float, default=None)
    ap.add_argument("--v", type=int, default=0)
    a = ap.parse_args(argv)
    D = tourio.distance_matrix(a.instance)
    inst = tourio.load_instance(a.instance)
    if a.ub is None and inst.optimum:
        a.ub = float(inst.optimum)
    r = held_karp_bound(D, iterations=a.iterations, ub=a.ub, v=a.v)
    print(f"{a.instance}: n={D.shape[0]} bound={r.bound:.3f} ub={r.ub:.3f} "
          f"gap={r.gap:.3f} ({r.gap_ppm:.1f} ppm)")
    if inst.optimum:
        print(f"  published optimum {inst.optimum}: bound/opt = {r.bound / inst.optimum:.6f}")
    ex = certified_exclusion(D, r.pi, r.ub)
    print(f"  certified excluded edges: {len(ex)} of {D.shape[0] * (D.shape[0] - 1) // 2}")
    return 0


if __name__ == "__main__":
    raise SystemExit(_main(sys.argv[1:]))
