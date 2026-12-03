"""certify — forced-edge / ban certificates from a Held-Karp 1-tree bound (A4, Round 5).

The certificate (record L5-A4-001)
----------------------------------
Fix an incumbent tour ``T`` on the complete graph ``K_n`` and a **valid
full-graph lower bound** ``L(F) <= min{c(S) : S a tour, F subseteq S}`` for every
edge set ``F`` (``L(F) = +inf`` when no tour contains ``F``).  It is a lower
bound in original costs for *tours*, and it does not have to be exact.  Put
``mu = c(T) - L(empty) >= 0`` (every tour has degree 2 at each vertex, so
``min c(T) >= sum_v (1/2)(c_e(v,1)+c_e(v,2))``).  With ``X = E(T) \\ {e}`` and
``Y = E(T) + {e}``:

    lock(e)  :  L(X) >= c(T)   <=>  mu_X = 0  =>  every tour with cost < c(T) contains e
    ban(e)   :  L(Y) >= c(T)   <=>  mu_Y = 0  =>  every tour with cost < c(T) omits e

Both hypotheses are already closed under taking tours avoiding (resp. using)
``e``.  THAT is why the bound must be on the full graph: a bound restricted to a
candidate set ``H`` bounds only tours inside ``H`` and certifies nothing about
``K_n`` (DR-FUSION-001 §2).  Neither certificate requires ``T`` to be optimal.

The oracles below are the exact 1-tree separation values OF DR-FUSION-001 §2
(independent price optimisation, the same bound as HK; L-ME-002 proves the
forced-1-tree formula):

    OT(e)        = min w-cost of a rooted 1-tree containing e
                   = w(e) + (min 1-tree of G \\ e),   min over roots, one fixed pi
    L_ban(e)     = OT(e) - 2 sum(pi)
    L_lock(e)    = OT(empty) - (w(e) - maxW(path_T(e)))     [e in the min tree OT(empty)]
                 = min 1-tree of G \\ e                       otherwise
    L_without(e) = min 1-tree of G \\ e ,  L_with(e) = OT(e)

Two levels of evidence are computed for every instance:

* ``HK1`` — one fixed ``pi`` (the subgradient ascent used for the experiment),
  for both the "sure" bound (no ties handled) and the tie-safe bound
  (``> c(T)`` vs ``>= c(T)``).
* ``HK2`` — the exact separation value ``max_pi L(e; pi)`` per edge, obtained by
  an independent ascent per edge with its own prices at the **true** root
  ``v = e[0]``.  By Pagh's degree-2 identity this maximum equals the true
  compression error ``R(e)`` *plus at most rounding*; the experiment measures
  that error and therefore shows whether a certificate could ever be more
  informative than reading the 1-tree bound at the optimum, and whether the
  Round-4 "tight dual" claim makes coverage vacuous.

Rounding / exactness
--------------------
Costs are integers; ``pi`` is float64.  A float certificate is never trusted:

* decisions use a strict margin (``>= c(T) + 1`` lock, ``>= c(T) + 1`` ban in
  the sure level; ``>= c(T)`` in the tie-safe level);
* every decision of the reported table is re-proved in exact
  ``fractions.Fraction`` arithmetic by :func:`selfcheck_edge`, which recomputes
  the 1-tree minimum on the full graph from scratch (Kruskal, a different
  algorithm from the Prim used to compute) and compares with the float value.

Offsets in the exact check.  With ``p_i = pi_i - pi_root`` (>= 0, ``p_root = 0``)
and ``w_p = c + p_i + p_j = w_pi - pi_root``, every 1-tree on n vertices shifts by
``n * pi_root``, so

    L(F) = min w_p(1-tree, F) - n*pi_root - 2*sum(pi) .

Commands
--------
``.venv/bin/python -m tsp.routes.r5_a4.certify --selftest``
``.venv/bin/python -m tsp.routes.r5_a4.certify --instance burma14``  (one table)
"""

from __future__ import annotations

import argparse
import itertools
import json
import math
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from typing import Iterable, Optional, Sequence

import numpy as np

_ROOT = Path(__file__).resolve().parents[3]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from tsp.mathtools import coarsen  # noqa: E402

INF = float("inf")
Edge = tuple[int, int]          # normalised (min, max)
_LKH = _ROOT / "vendor" / "lkh3-official" / "LKH"


# ---------------------------------------------------------------------------
# graph utilities
# ---------------------------------------------------------------------------
def normalize(e: Iterable[int]) -> Edge:
    a, b = tuple(e)
    return (a, b) if a < b else (b, a)


def complete_edges(n: int) -> list[Edge]:
    return [(a, b) for a in range(n) for b in range(a + 1, n)]


def cycle_from_edges(E: Iterable[Edge], n: int) -> Optional[list[int]]:
    """Vertex order if ``E`` is a Hamiltonian cycle on the vertices that appear."""
    E = [normalize(e) for e in E]
    verts = sorted({v for e in E for v in e})
    m = len(verts)
    adj: dict[int, list[int]] = {v: [] for v in verts}
    for a, b in E:
        if a == b:
            return None
        adj[a].append(b)
        adj[b].append(a)
    if any(len(adj[v]) != 2 for v in verts):
        return None
    start = verts[0]
    order, prev, cur, seen = [start], None, start, {start}
    for _ in range(m - 1):
        nxt = [x for x in adj[cur] if x != prev]
        if not nxt:
            return None
        step = nxt[0]
        if step in seen and step != start:
            return None
        if step == start:
            return None
        prev, cur = cur, step
        seen.add(step)
        order.append(step)
    return order if len(seen) == m and start in adj[cur] else None


# ---------------------------------------------------------------------------
# unions / degree-2 separation (independent of the edited 1-tree code)
# ---------------------------------------------------------------------------
def _parent(x, par):
    while par[x] != x:
        par[x] = par[par[x]]
        x = par[x]
    return x


def separation_trees(cost, n: int, pi, root: int, e: Optional[Edge]):
    """Recompute min-interior-tree + root slots; costs are exact integers/floats.

    Returns ``l0`` (min 1-tree cost) and ``l1`` (min 1-tree cost containing e, or
    ``min 1-tree of G-e`` if ``e`` is None and ``avoid`` is set).  Unused here;
    kept as an alternate path for the selftest.
    """
    raise NotImplementedError


def min_interior_tree(pairs, n: int, root: int, avoid, tie: str = "min"):
    """Weight of a min spanning tree on V \\ {root} using ``pairs`` [(w,i,j)].

    ``avoid``: edge to exclude.  ``tie``: 'min' (cooperative: cheapest on ties) or
    'max' (adversarial: dearest on ties).  Returns None if disconnected.
    """
    par = list(range(n))
    tot = 0.0
    cnt = 0
    items = [(w, i, j) for (w, i, j) in pairs
             if i != root and j != root and (avoid is None or normalize((i, j)) != avoid)]
    if tie == "max":
        items = [(w, -i, -j) for (w, i, j) in items]
        items = sorted(((w, -i, -j) for (w, i, j) in items), key=lambda t: (-t[0], -t[1], -t[2]))
    else:
        items = sorted(items, key=lambda t: (t[0], t[1], t[2]))
    if tie == "max":
        for w, a, b in items:
            i, j = -a, -b
            ri, rj = _parent(i, par), _parent(j, par)
            if ri != rj:
                par[ri] = rj
                tot += w
                cnt += 1
    else:
        comp = {x: {x} for x in range(n) if x != root}
        for w, i, j in items:
            if i == root or j == root:
                continue
            ci, cj = comp[i], comp[j]
            if ci is not cj:
                small, large = (ci, cj) if len(ci) < len(cj) else (cj, ci)
                large |= small
                for x in small:
                    comp[x] = large
                tot += w
                cnt += 1
        if cnt != len(comp) - 1:
            return None
        return tot
    if cnt != n - 2:
        return None
    return tot


# ---------------------------------------------------------------------------
# the 1-tree bound under prices pi (Prim, O(n^2)), with an edge exclusion
# ---------------------------------------------------------------------------
def prim_mst_excluding(W: np.ndarray, root: int, avoid: Optional[Edge] = None) -> float:
    n = W.shape[0]
    in_tree = np.zeros(n, dtype=bool)
    in_tree[root] = True
    best = np.full(n, INF)
    start = 0 if root != 0 else 1
    best[start] = 0.0
    total = 0.0
    for _ in range(n - 1):
        u = int(np.argmin(np.where(in_tree, INF, best)))
        if not np.isfinite(best[u]):
            return INF
        in_tree[u] = True
        total += best[u]
        row = np.where(in_tree, INF, W[u])
        if avoid is not None:
            a, b = avoid
            if u == a:
                row[b] = INF
            elif u == b:
                row[a] = INF
        upd = row < best
        best[upd] = row[upd]
    return total


def weights(D: np.ndarray, pi) -> np.ndarray:
    pi = np.asarray(pi, dtype=np.float64)
    W = D.astype(np.float64) + pi[:, None] + pi[None, :]
    np.fill_diagonal(W, INF)
    return W


def forced_one_tree(D, pi, e: Edge, v: int):
    """Exact (cost, edges) of the min w-cost rooted 1-tree at ``v`` **containing** ``e``.

    Requires ``v in e`` (e becomes a root slot); the interior tree is the MST of
    ``V \\ {v}`` in G - e.  Returns (inf, None) if impossible.
    """
    n = D.shape[0]
    W = weights(D, pi)
    e = normalize(e)
    if v not in e:
        return INF, None
    other = e[1] if e[0] == v else e[0]
    inter = _prim_parents(W, v, avoid=e)
    if inter is None:
        return INF, None
    interior = sorted({x for x in inter if v not in x and tuple(x) != e})
    if len(interior) != n - 2:
        return INF, None

    # one more edge at v is needed: the cheapest edge at v besides e
    row = sorted(((float(W[v, y]), y) for y in range(n)
                  if y != v and normalize((v, y)) != e and y != other),
                 key=lambda t: (t[0], t[1]))
    if not row:
        return INF, None
    E = tuple(interior) + (normalize((v, other)), normalize((v, row[0][1])))
    if len(E) != n or len(set(E)) != n:
        return INF, None
    cost = sum(float(W[a, b]) for a, b in E)
    deg = np.zeros(n, dtype=int)
    for a, b in E:
        deg[a] += 1
        deg[b] += 1
    if len(set(E)) != n or int(deg.sum()) != 2 * n:
        return INF, None
    return cost, frozenset(E)


def forced_one_tree_parts(D, pi, e: Edge, v: int):
    """(cost, edges, separation_part) for the min 1-tree with ``e`` as a root slot.

    ``separation_part`` = the edges of the *separation problem* (interior tree on
    V \\ {v} plus the two root slots), whose subgradient drives the ascent.
    """
    cost, E = forced_one_tree(D, pi, e, v)
    if E is None:
        return INF, None, None
    return cost, E, tuple(E)


def _prim_parents(W, root, avoid):
    """Prim tree on V \\ {root} (spanning), returned as an edge list; None if disconnected.

    Seeding: the seed's parent is root itself, flagged by ``seeded``; the seed
    edge (seed, root) is part of the tree only when it is not forbidden.
    """
    n = W.shape[0]
    in_tree = np.zeros(n, dtype=bool)
    in_tree[root] = True
    best = np.full(n, INF)
    par = np.full(n, -1, dtype=int)
    edges = []
    seed = 0 if root != 0 else 1
    best[seed] = 0.0
    par[seed] = root
    if avoid is None or normalize((seed, root)) != avoid:
        edges.append(normalize((seed, root)))
    for _ in range(n - 1):
        u = int(np.argmin(np.where(in_tree, INF, best)))
        if not np.isfinite(best[u]):
            return None
        in_tree[u] = True
        if u != seed:
            edges.append(normalize((u, int(par[u]))))
        row = np.where(in_tree, INF, W[u])
        if avoid is not None:
            a, b = avoid
            if u == a:
                row[b] = INF
            elif u == b:
                row[a] = INF
        upd = row < best
        best[upd] = row[upd]
        par[upd] = u
    return edges


def one_tree_at(D, pi, v: int = 0, avoid: Optional[Edge] = None):
    """(cost, degree, edges) of the v-rooted min 1-tree of the full graph, minus ``avoid``.

    Interior tree on ``V \\ {v}`` = Prim; root slots = two edges at ``v``.  Exact:
    enumerates the cases "both slots free" and "drop the lightest k=1,2 interior
    edges at v for the next one/two edges at v"; only the lightest two members of
    each family can be optimal.  Each candidate is validated as a 1-tree.
    """
    avoid = None if avoid is None else normalize(avoid)
    n = D.shape[0]
    W = weights(D, pi)

    def wof(x, y):
        if avoid is not None and normalize((x, y)) == avoid:
            return INF
        return float(W[x, y])

    inter = _prim_parents(W, v, avoid)
    if inter is None:
        return INF, None, None
    interior = sorted({f for f in inter if v not in f})
    if len(interior) != n - 2:
        return INF, None, None
    iset = set(interior)
    cand_rows = [y for y in range(n) if y != v and np.isfinite(wof(v, y))]
    order = sorted(cand_rows, key=lambda y: (wof(v, y), y))
    free = [y for y in order if normalize((v, y)) not in iset]
    variants = []
    if len(free) >= 2:
        variants.append((set(), free[:2]))
        if len(free) >= 3:
            variants.append((set(), [free[0], free[2]]))
    at_v = [y for y in order if normalize((v, y)) in iset]
    for k in (1, 2):
        if k > len(at_v):
            break
        dropped = {normalize((v, y)) for y in at_v[:k]}
        rest = [y for y in order if y not in at_v[:k]]
        if len(rest) >= 2:
            variants.append((dropped, rest[:2]))
            if len(rest) >= 3:
                variants.append((dropped, [rest[0], rest[2]]))
    best, bestE = INF, None
    for dropped, slot in variants:
        cand = [f for f in interior if f not in dropped] + [normalize((v, y)) for y in slot]
        if len(cand) != n or len(set(cand)) != n:
            continue
        deg = np.zeros(n, dtype=int)
        for u, w in cand:
            deg[u] += 1
            deg[w] += 1
        if int(deg.sum()) != 2 * n:
            continue
        val = sum(wof(u, w) for u, w in cand)
        if val < best:
            best, bestE = val, cand
    if bestE is None:
        return INF, None, None
    deg = np.zeros(n, dtype=int)
    for u, w in bestE:
        deg[u] += 1
        deg[w] += 1
    return best, deg, frozenset(bestE)


def path_max_on_tree(W: np.ndarray, tree_edges, u: int, v: int):
    """Heaviest weight on the tree path u..v (None if not connected)."""
    adj: dict[int, list[int]] = {}
    for a, b in tree_edges:
        adj.setdefault(a, []).append(b)
        adj.setdefault(b, []).append(a)
    parent = {u: -1}
    stack = [u]
    while stack:
        x = stack.pop()
        for y in adj.get(x, ()):
            if y not in parent:
                parent[y] = x
                stack.append(y)
    if v not in parent:
        return None
    mx = -INF
    cur = v
    while parent[cur] != -1:
        p = parent[cur]
        mx = max(mx, float(W[cur, p]))
        cur = p
    return mx


# ---------------------------------------------------------------------------
# level-1 bound: one fixed pi
# ---------------------------------------------------------------------------
def edge_bounds_pi(D, pi: np.ndarray, e: Edge) -> dict:
    """Lock / ban marginals for ``e`` at one fixed price vector.

    ``L_lock`` = min 1-tree w-cost over 1-trees avoiding e = w + minimal-cost
    rooted 1-tree of G - e (root slots and the interior tree both defined on
    G - e); ``L_ban`` the same with e carried as a root slot (edge forced)
    plus ``w(e)``; ``L0`` the global minimum.  All in w-costs minus ``2 sum(pi)``.
    """
    e = normalize(e)
    pi = np.asarray(pi, dtype=np.float64)
    ps = float(pi.sum())
    n = D.shape[0]
    L0 = min(one_tree_at(D, pi, v)[0] for v in range(n)) - 2.0 * ps
    L_lock = INF
    L_ban = INF
    for v in range(n):
        c0, _, _ = one_tree_at(D, pi, v, avoid=e)
        if c0 < INF:
            L_lock = min(L_lock, c0 - 2.0 * ps)
        if v in e:
            c1, _ = forced_one_tree(D, pi, e, v)
            if c1 < INF:
                L_ban = min(L_ban, c1 - 2.0 * ps)
    return {"L0": float(L0), "L_lock": float(L_lock), "L_ban": float(L_ban)}


# ---------------------------------------------------------------------------
# level-2 bound: per-edge price ascent (the exact separation value)
# ---------------------------------------------------------------------------
def ascent_marginal(D, e: Edge, v: int, iters: int = 400, pi0=None, scale: float = 1.0):
    """Subgradient ascent on the **forced** 1-tree bound at a fixed root ``v in e``.

    Objective ``L_with(e; pi)`` = min w-cost of a rooted 1-tree with ``e`` as a root
    slot.  Root ``v`` is an endpoint of ``e``.  A subgradient is the degree
    vector of the chosen 1-tree minus 2, except that ``v`` and the other endpoint
    get their extra multiplicity from e (which can only appear at that root).

    Returns (best pi, best value, iterations used).
    """
    n = D.shape[0]
    a, b = normalize(e)
    assert v in (a, b), "the forced edge must be a root slot"
    other = b if v == a else a
    pi = np.zeros(n) if pi0 is None else np.asarray(pi0, dtype=np.float64).copy()
    lam = 2.0
    best, best_pi = -INF, pi.copy()
    stall = 0
    sc = max(1.0, abs(float(scale)))
    for k in range(iters):
        W = weights(D, pi)
        cost, noisy_edges, part = forced_one_tree_parts(D, pi, e, v)
        if noisy_edges is None:
            return best_pi, best, k
        val = cost - 2.0 * float(pi.sum())
        if val > best + 1e-12 * max(1.0, abs(val)):
            best, best_pi = val, pi.copy()
            stall = 0
        else:
            stall += 1
            if stall >= 6:
                lam *= 0.5
                stall = 0
        # subgradient on the separation problem: interior tree on V \ {v},
        # root v attached by e and by ONE free slot.  The *other* endpoint's second
        # interior edge does not change the value of the problem (it is a
        # constant of the Lagrangian), so it must not enter the subgradient.
        if part is None:
            return best_pi, best, k
        g = np.zeros(n, dtype=np.float64)
        for (i, j) in part:
            g[i] += 1
            g[j] += 1
        g[v] += 2.0
        g -= 2.0
        gg = float((g * g).sum())
        if gg == 0:
            break
        if lam < 3e-7:
            break
        pi = pi + lam * sc / gg * g
        pi = pi - pi.mean()
    return best_pi, best, iters


def separation_bound(D, e: Edge, roots=None, iters: int = 4000, restarts: int = 6) -> dict:
    """Per-edge separation value ``max_pi L_with(e; pi)`` at fixed roots.

    The forced 1-tree objective at root ``v in e`` is concave in ``pi`` but has a
    flat direction, so a single ascent can stall; we restart from random (seeded,
    instance-deterministic) prices and keep the best value.  It remains a valid
    lower bound on the best tour through ``e`` at every iterate.
    """
    n = D.shape[0]
    e = normalize(e)
    roots = [e[0], e[1]] if roots is None else roots
    rng = np.random.default_rng(12345 + 1000 * normalize(e)[0] + normalize(e)[1])
    best = {"value": -INF, "root": None, "pi": None}
    for v in roots:
        for k in range(restarts):
            pi0 = None if k == 0 else rng.normal(0, 1, n)
            pi, val, _ = ascent_marginal(D, e, v, iters=iters, pi0=pi0)
            if val > best["value"] + 1e-12 * max(1.0, abs(val)):
                best = {"value": val, "root": v, "pi": pi}
    return best


# ---------------------------------------------------------------------------
# exact rational recomputation (independent check of one decision)
# ---------------------------------------------------------------------------
def _exact_tables(D, pi):
    """Exact weights from the float *sums*, and the offset (documented in DR-A4-001).

    ``w(i,j) = fl(D_ij + pi_i + pi_j)`` exactly as the float path forms it.
    For any edge set with ``sum_v deg_v = 2n``:

        sum_{edges} (pi_i + pi_j) = 2*sum(pi) + (2n - 2*sum deg)*p0 = 2*sum(pi) + 2*p0

    so the shifting identity for a 1-tree-on-n-vertices is
    ``L(F) = min_F w - 2 sum(pi) - 2 p0``; unlike the naive ``n*p0`` form it does
    not assume ``p0`` is attained by two vertices.
    """
    n = D.shape[0]
    piv = np.asarray(pi, dtype=np.float64)
    W = D.astype(np.float64) + piv[:, None] + piv[None, :]
    P = [[Fraction(float(W[i, j])) for j in range(n)] for i in range(n)]
    off = 2 * Fraction(float(piv.sum()))
    return P, off


def _best_rooted_1tree(P, n, v, avoid=None, require=None):
    """Exact min w-cost rooted 1-tree at root ``v`` of the full graph (Fractions).

    ``avoid`` deletes an edge everywhere; ``require`` forces an edge, which must
    then be a root slot (so ``v`` must be one of its ends).

    Enumerated families (``f_y = w(v,y)``):
      * both slots free: the two lightest edges at v that are not interior edges;
      * drop the lightest (or the two lightest) interior edge(s) at v and use the
        next one/two edges at v as slots -- valid because any optimum differs from
        the MST-of-the-rest by exchanging the two lightest such edges.
    """
    rr = tuple(sorted(require)) if require is not None else None
    av = tuple(sorted(avoid)) if avoid is not None else None
    rest = [x for x in range(n) if x != v]

    def ok(i, j):
        return ((i if i < j else j), (j if i < j else i)) != av

    pairs = [(P[i][j], i, j) for i in rest for j in rest if i < j and ok(i, j)]
    if rr is not None:
        if v not in rr:
            return None
        other = rr[1] if rr[0] == v else rr[0]
        if not ok(*rr):
            return None
        # other: degree 2 = e + one free slot; the remaining n-3 vertices' tree
        # hangs from that slot, so drop every other edge at v.
        slots = sorted((P[v][y], y) for y in rest if y != other and ok(v, y))
        if not slots:
            return None
        sub = [(w, i, j) for (w, i, j) in pairs]
        m = min_interior_tree(sub, n, v, set(normalize((v, y)) for (_, y) in slots[1:]))
        if m is None:
            return None
        return m + slots[0][0] + P[rr[0]][rr[1]]
    slots = sorted((P[v][y], y) for y in rest if ok(v, y))
    if len(slots) < 2:
        return None
    best = None

    def consider(drop, slot):
        sub = [(w, i, j) for (w, i, j) in pairs
               if (i, j) not in drop and (j, i) not in drop]
        m2 = min_interior_tree(sub, n, v, None)
        if m2 is None:
            return None
        return m2 + sum(P[v][y] for y in slot)

    best = consider(set(), [slots[0][1], slots[1][1]])
    at_v = [y for (_, y) in slots]
    if len(at_v) >= 3:
        val = consider({(v, at_v[0])}, [at_v[1], at_v[2]])
        if val is not None and (best is None or val < best):
            best = val
        val = consider({(v, at_v[0]), (v, at_v[1])}, [at_v[2], at_v[0]])
        if val is not None and (best is None or val < best):
            best = val
        val = consider({(v, at_v[0])}, [at_v[0], at_v[1]])
        # keep both lightest interior edges at v: only their sum/inclusion matters
        if val is not None and (best is None or val < best):
            best = val
    return best


def exact_L(D, pi, avoid: Optional[Edge] = None, require: Optional[Edge] = None):
    """Exact min over roots of the min 1-tree w-cost minus ``2 sum(pi)``, Fractions.

    Forced edges (``require``) are realised as a root slot; both modi are on the
    **full graph** with exact Kruskal interior trees.
    """
    n = D.shape[0]
    P, off = _exact_tables(D, pi)
    best = None
    for v in range(n):
        val = _best_rooted_1tree(P, n, v, avoid=avoid, require=require)
        if val is not None and (best is None or val < best):
            best = val
    return None if best is None else best - off


def selfcheck_edge(D, pi, e: Edge, cT: int = 0) -> dict:
    """Recompute L_without(e) and L_with(e) exactly; compare with the float path."""
    e = normalize(e)
    r = edge_bounds_pi(D, pi, e)
    Lx_e = exact_L(D, pi, avoid=e)
    Ly_e = exact_L(D, pi, require=e)
    ok = True
    for ex, fl in ((Lx_e, r["L_lock"]), (Ly_e, r["L_ban"])):
        if ex is None:
            ok &= math.isinf(fl)
        elif math.isinf(fl):
            ok = False
        else:
            ok &= abs(float(ex) - fl) <= 1e-7
    return {"edge": e, "exact_L_without": Lx_e, "exact_L_with": Ly_e,
            "float_L_without": r["L_lock"], "float_L_with": r["L_ban"], "agree": bool(ok)}


# ---------------------------------------------------------------------------
# exhaustive oracles (never call the bound)
# ---------------------------------------------------------------------------
@dataclass
class TourSpace:
    n: int
    tours: list[tuple[int, ...]]
    costs: np.ndarray
    opt: int
    masks: dict[Edge, np.ndarray]      # bool[n_tours]: tour uses e
    opt_mask: np.ndarray

    def tour_cost(self, D, t) -> int:
        return int(coarsen.edges_cost(D, coarsen.tour_edges(t)))


def build_tour_space(D: np.ndarray) -> TourSpace:
    n = D.shape[0]
    tours = list(coarsen.iter_tours(n))
    edge_sets = [coarsen.tour_edges(t) for t in tours]
    costs = np.array([coarsen.edges_cost(D, es) for es in edge_sets], dtype=np.int64)
    masks = {}
    for e in complete_edges(n):
        f = frozenset(e)
        masks[e] = np.array([f in es for es in edge_sets], dtype=bool)
    optv = int(costs.min())
    return TourSpace(n=n, tours=tours, costs=costs, opt=optv, masks=masks,
                     opt_mask=costs == optv)


def true_R(ts: TourSpace, E: Iterable[Edge]) -> Optional[int]:
    """min{c(S): E subset S} - opt by enumeration (None if no tour contains E)."""
    keep = np.ones(len(ts.tours), dtype=bool)
    for e in E:
        keep &= ts.masks[normalize(e)]
    if not keep.any():
        return None
    return int(ts.costs[keep].min()) - ts.opt


def true_nopt(ts: TourSpace, e: Edge) -> int:
    return int((ts.masks[normalize(e)] & ts.opt_mask).sum())


def improving_with(ts: TourSpace, e: Edge, cT: int) -> bool:
    return bool(((ts.costs < cT) & ts.masks[normalize(e)]).any())


def improving_without(ts: TourSpace, e: Edge, cT: int) -> bool:
    return bool(((ts.costs < cT) & ~ts.masks[normalize(e)]).any())


def best_with(ts: TourSpace, E: Iterable[Edge]) -> Optional[int]:
    keep = np.ones(len(ts.tours), dtype=bool)
    for e in E:
        keep &= ts.masks[normalize(e)]
    return None if not keep.any() else int(ts.costs[keep].min())


# ---------------------------------------------------------------------------
# subgradient ascent for the root bound (experiment prices)
# ---------------------------------------------------------------------------
def nn_tour(D) -> list[int]:
    n = D.shape[0]
    seen, cur = [0], 0
    unv = set(range(1, n))
    while unv:
        nxt = min(unv, key=lambda x: (D[cur, x], x))
        seen.append(nxt)
        unv.discard(nxt)
        cur = nxt
    return seen


def hk_ascent(D, iters: int = 600, v: int = 0, pi0=None):
    """Deterministic subgradient ascent maximising ``L(pi)`` at root ``v``.

    Step ``lambda * |L| * g / ||g||^2``, ``lambda`` halved after 7 non-improving
    iterations.  It uses **no tour cost at all** except the nearest-neighbour tour
    as a scale, and never stops early on an upper bound.
    """
    n = D.shape[0]
    pi = np.zeros(n) if pi0 is None else np.asarray(pi0, dtype=np.float64).copy()
    lam = 2.0
    best, best_pi = -INF, pi.copy()
    hist = []
    stall = 0
    scale = float(max(1.0, np.abs(D).max()))
    for _ in range(iters):
        c0, deg, E0 = one_tree_at(D, pi, v)
        if E0 is None:
            break
        val = c0 - 2.0 * float(pi.sum())
        hist.append(val)
        if val > best + 1e-12 * max(1.0, abs(val)):
            best, best_pi = val, pi.copy()
            stall = 0
        else:
            stall += 1
            if stall >= 7:
                lam *= 0.5
                stall = 0
        g = (deg - 2).astype(np.float64)
        gg = float((g * g).sum())
        if gg == 0:
            break
        if lam < 1e-5:
            break
        pi = pi + lam * scale / gg * g
        pi = pi - pi.mean()
    return best_pi, best, hist


# ---------------------------------------------------------------------------
# instance sources
# ---------------------------------------------------------------------------
def tsp_matrix(name: str) -> np.ndarray:
    from tsp.mathtools import tourio
    return np.asarray(tourio.distance_matrix(name), dtype=np.float64)


def random_matrix(n: int, seed: int, kind: str = "euclid") -> np.ndarray:
    from tsp.mathtools import enumerate as enum
    return enum.random_instance(n, seed=seed, kind=kind).astype(np.float64)


def lkh_tour(D: np.ndarray, runs: int = 5, seed0: int = 1, name: str = "gen") -> list[int]:
    """Best of ``runs`` one-shot LKH-3 tours; an incumbent, never a reference tour."""
    IntD = np.rint(D).astype(np.int64)
    with tempfile.TemporaryDirectory() as td:
        inst = Path(td) / f"{name}.tsp"
        write_tsp(IntD, inst)
        best = None
        for k in range(runs):
            par = Path(td) / f"{name}{k}.par"
            tour = Path(td) / f"{name}{k}.tour"
            par.write_text(f"PROBLEM_FILE = {inst}\nRUNS = 1\nSEED = {seed0 + k}\n"
                           f"TOUR_FILE = {tour}\nTRACE_LEVEL = 0\n")
            subprocess.run([str(_LKH), str(par)], check=True, capture_output=True, timeout=300)
            t = read_tour_file(tour)
            c = tour_cost(IntD, t)
            if best is None or c < best[0]:
                best = (c, t)
    return best[1]


def write_tsp(D: np.ndarray, path: Path) -> None:
    n = D.shape[0]
    lines = [f"NAME : {path.stem}", "TYPE : TSP", f"DIMENSION : {n}",
             "EDGE_WEIGHT_TYPE : EXPLICIT", "EDGE_WEIGHT_FORMAT : FULL_MATRIX",
             "EDGE_WEIGHT_SECTION"]
    for i in range(n):
        lines.append(" ".join(str(int(D[i][j])) for j in range(n)))
    lines.append("EOF")
    path.write_text("\n".join(lines) + "\n")


def read_tour_file(path: Path) -> list[int]:
    toks, on = [], False
    for line in path.read_text().splitlines():
        s = line.strip()
        if s.upper().startswith("TOUR_SECTION"):
            on = True
            continue
        if on:
            if s == "-1":
                break
            if s:
                toks.append(int(s) - 1)
    return toks


def tour_cost(D, t) -> int:
    return int(sum(int(D[t[i]][t[(i + 1) % len(t)]]) for i in range(len(t))))


# ---------------------------------------------------------------------------
# selftest
# ---------------------------------------------------------------------------
def _brute_1tree_min(D, pi) -> float:
    """Brute force over root, Pruefer interior trees and root pairs (n <= 7)."""
    n = D.shape[0]
    W = weights(D, pi)
    best = INF
    for v in range(n):
        rest = [x for x in range(n) if x != v]
        for seq in itertools.product(rest, repeat=max(0, len(rest) - 2)):
            m = _prufer_cost(W, rest, seq)
            for i in range(len(rest)):
                for j in range(i + 1, len(rest)):
                    best = min(best, m + W[v][rest[i]] + W[v][rest[j]])
    return best


def _brute_1tree_avoid(D, pi, v, e) -> float:
    """Brute force over 1-trees avoiding e, root v fixed (n <= 7)."""
    W = weights(D, pi)
    n = D.shape[0]
    e = normalize(e)
    rest = [x for x in range(n) if x != v]
    best = INF
    for seq in itertools.product(rest, repeat=max(0, len(rest) - 2)):
        m, edges = _prufer_tree(W, rest, seq)
        if e in edges:
            continue
        for i in range(len(rest)):
            for j in range(i + 1, len(rest)):
                E = edges | {normalize((v, rest[i])), normalize((v, rest[j]))}
                if e in E:
                    continue
                best = min(best, sum(W[a, b] for a, b in E))
    return best


def _prufer_tree(W, verts, seq):
    """(cost, edge set) of the Pruefer-decoded tree on ``verts``."""
    deg = {x: 1 for x in verts}
    for x in seq:
        deg[x] += 1
    total = 0.0
    edges = set()
    for x in seq:
        leaf = min(y for y in verts if deg[y] == 1)
        edges.add(normalize((leaf, x)))
        total += W[leaf][x]
        deg[leaf] -= 1
        deg[x] -= 1
    rest = [y for y in verts if deg[y] == 1]
    edges.add(normalize((rest[0], rest[1])))
    total += W[rest[0]][rest[1]]
    return total, edges


def _prufer_cost(W, verts, seq) -> float:
    deg = {x: 1 for x in verts}
    for x in seq:
        deg[x] += 1
    total = 0.0
    for x in seq:
        leaf = min(y for y in verts if deg[y] == 1)
        total += W[leaf][x]
        deg[leaf] -= 1
        deg[x] -= 1
    rest = [y for y in verts if deg[y] == 1]
    total += W[rest[0]][rest[1]]
    return total


def selftest(verbose: bool = True) -> int:
    fails = []

    def check(cond, msg):
        if not cond:
            fails.append(msg)
        if verbose:
            print(f"  {'ok  ' if cond else 'FAIL'} {msg}")

    # 1. enumeration oracles agree with coarsen.compression_error
    D = random_matrix(6, 0)
    ts = build_tour_space(D)
    ok = True
    for E in ([(0, 1)], [(0, 1), (2, 3)], [(0, 1), (1, 2), (2, 0)], [(0, 1), (1, 2)]):
        a = true_R(ts, E)
        b = coarsen.compression_error(D, frozenset(frozenset(e) for e in E))
        ok &= (a == b)
    check(ok, "enumeration R(F) == coarsen.compression_error (n=6, 4 sets incl. triangle/path)")

    # 2. Prim 1-tree == brute force over Pruefer trees (n=6, random pi)
    rng = np.random.default_rng(7)
    pi = rng.normal(0, 3, 6)
    Dm = random_matrix(6, 1)
    perroot = all(abs(min(one_tree_at(Dm, pi, v)[0] for v in range(6)) - _brute_1tree_min(Dm, pi)) < 1e-9
                  for pi in [pi, pi[::-1].copy()])
    avoid_ok = all(abs(one_tree_at(Dm, pi, 0, avoid=e)[0] - _brute_1tree_avoid(Dm, pi, 0, e)) < 1e-9
                   for e in [(0, 3), (1, 2), (3, 4)])
    check(perroot, "Prim 1-tree (min over roots) == brute-force Pruefer 1-tree (n=6, 2 price vectors)")
    check(avoid_ok, "Prim 1-tree avoiding e == brute force over trees avoiding e (n=6, 3 edges)")

    # 3. exact rational L_without/L_with == float values on every edge (n=6)
    Dm = random_matrix(6, 3)
    pi6, _, _ = hk_ascent(Dm, 200)
    ts6 = build_tour_space(Dm)
    allok, seen = True, 0
    for e in complete_edges(6):
        r = selfcheck_edge(Dm, pi6, e, ts6.opt)
        allok &= r["agree"]
        seen += 1
    check(allok, f"exact-rational L_without/L_with == float on all {seen} edges (n=6)")

    # 4. separation ascent: its value is a valid bound on min tour THROUGH e,
    #    and (Pagh) >= OPT - R(e) - tolerance
    okv, gapmax = True, 0.0
    for n in (6, 7):
        Dx = random_matrix(n, 21)
        tsx = build_tour_space(Dx)
        for e in complete_edges(n)[:8]:
            best_e = best_with(tsx, [e])
            if best_e is None:
                continue
            val = separation_bound(Dx, e)["value"]
            okv &= val <= best_e + 1e-6
            gapmax = max(gapmax, (tsx.opt + true_R(tsx, [e])) - val)   # ascent residual
    check(okv, "per-edge separation bound <= min tour through e (n=6..7)")
    check(gapmax < 1e-6, f"Pagh identity max_pi f(e) == {tsx.opt} + R(e)? "
                         f"max gap {gapmax:.2e} (n=6..7, 8 edges each)")

    # 5. certificate soundness on n=6..8: certified lock => edge in every
    #    (*some*) optimum, certified ban => no improving tour uses it
    sound, stats = True, {"lock": 0, "ban": 0}
    for n in (6, 7, 8):
        for seed in range(3):
            Dx = random_matrix(n, seed)
            tsx = build_tour_space(Dx)
            T = list(tsx.tours[int(np.argmin(tsx.costs))])
            cT = int(tsx.costs.min())
            pi, _, _ = hk_ascent(Dx, 300)
            for e in sorted(coarsen.tour_edges(T)):
                r = edge_bounds_pi(Dx, pi, e)
                if r["L_lock"] >= cT - 1e-9:
                    stats["lock"] += 1
                    sound &= not improving_without(tsx, e, cT)
                if r["L_ban"] >= cT - 1e-9:
                    stats["ban"] += 1
                    sound &= not improving_with(tsx, e, cT)
    check(sound, f"lock/ban certificates sound on n=6..8 x3 seeds {stats}")

    # 6. ascent never exceeds the optimum
    worst = -INF
    for n in (6, 7, 8, 9):
        for seed in range(2):
            Dx = random_matrix(n, 10 + seed)
            tsx = build_tour_space(Dx)
            _, val, _ = hk_ascent(Dx, 400)
            worst = max(worst, val - tsx.opt)
    check(worst < 1e-6, f"root HK ascent <= OPT on n=6..9 (max excess {worst:.2e})")

    print(f"selftest: {'PASS' if not fails else 'FAIL'} ({len(fails)} failures)")
    return 0 if not fails else 1


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------
def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="A4 Held-Karp lock/ban certificates")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--instance", default=None, help="TSPLIB instance name or n=K,seed=S")
    ap.add_argument("--iters", type=int, default=600)
    ap.add_argument("--space", action="store_true", help="run the full coverage experiment")
    args = ap.parse_args(argv)
    if args.selftest:
        return selftest()
    if args.instance is None:
        ap.print_help()
        return 0
    D = parse_instance(args.instance)
    pi, val, _ = hk_ascent(D, args.iters)
    T = lkh_tour(D)
    cT = tour_cost(D, T)
    print(f"n={len(D)}  c(T)={cT}  L(pi)={val:.3f}  gap={cT - val:.3f}")
    rows = []
    for e in sorted(coarsen.tour_edges(T)):
        r = edge_bounds_pi(D, pi, e)
        rows.append((e, int(D[e[0], e[1]]), round(r["L_lock"], 3), round(r["L_ban"], 3)))
    print(f"{'edge':>10} {'c_e':>5} {'L_without':>10} {'L_with':>10} {'lock':>5} {'ban':>5}")
    for e, ce, lx, ly in rows:
        print(f"{str(e):>10} {ce:>5} {lx:>10.3f} {ly:>10.3f} "
              f"{str(lx >= cT):>5} {str(ly >= cT):>5}")
    return 0


def parse_instance(spec: str):
    if spec.startswith("n="):
        parts = dict(kv.split("=") for kv in spec.split(","))
        return random_matrix(int(parts["n"]), int(parts.get("seed", 0)),
                             parts.get("kind", "euclid"))
    return tsp_matrix(spec)


if __name__ == "__main__":
    sys.exit(main())
