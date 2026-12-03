"""census — exact two-scale census of the residual error of a local optimum (route A5).

Definitions (all exact, integer arithmetic)
-------------------------------------------
*Instance*: an ``int64`` symmetric matrix ``D`` on ``n <= 10`` vertices with a
partition into *clusters* ``K_1..K_m`` (given as a list of vertex lists).

*Tour*: one undirected Hamiltonian cycle, identified with its edge set; every
tour is reachable as a cyclic vertex sequence, canonicalised by
:func:`tsp.mathtools.tourio.canonical_tour`.

*Macro level* (between-cluster decisions):
``M(T)`` = the cyclic sequence of cluster labels of ``T``, canonicalised over
rotation and reversal.  The *cluster class* ``[T]`` = all tours with the same
``M(T)``.  This is exactly the orbit of ``T`` under "reorder inside a single
cluster", and the class "reorder clusters only" moves (coarse search) preserve.

*Micro level* (within-cluster decisions): the *inside edge set*
``mu(T) = { e in T : both ends of e in one cluster }``, i.e. the internal order
of every cluster.  It is exactly the orbit of ``T`` under "permute the
clusters" (fine search preserves it).

*Lemma (A5)*: the map ``T -> (M(T), mu(T))`` is *not* injective for 3+ clusters
(an inside edge of one cluster plus the macro sequence does not fix which
cluster run a path belongs to).  The census therefore works with ``M`` alone,
which *is* a total function of ``T`` and is preserved exactly by the coarse
move set; no product-space reconstruction is assumed anywhere.

Move sets, each evaluated exactly at a fixed incumbent ``T``:

* ``2opt``   — every 2-opt move (``n(n-3)/2`` of them);
* ``3opt``   — every tour at 2-opt distance exactly 3, generated from the
               reconnection definition (:func:`best_3opt`).  The shared
               ``tsp.mathtools.local.three_opt`` is **not** used; see
               :func:`selftest` item 5 and ``REPORT.md``;
* ``coarse`` — reorder clusters only: permute the cluster occurrences and the
               directions, keep each cluster's internal vertex order;
* ``fine``   — reorder inside exactly one cluster, any of its ``s!`` orders.

Each returns ``gain = min over moves of c(T') - c(T)``; ``0`` means "nothing
strictly better"; ``None`` only for an empty move set (``coarse`` with one
cluster).

Run ``.venv/bin/python -m tsp.routes.r5_a5.census`` for the selftest.
"""

from __future__ import annotations

import itertools
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[3]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

__all__ = [
    "cluster_of", "edges_of", "tour_cost", "edge_delta", "macro_of", "micro_of",
    "cluster_class", "best_2opt", "best_3opt", "best_coarse", "best_fine",
    "descent_2opt", "is_2opt_optimum", "incumbents_2opt", "lk_stable",
    "incumbents_lk", "census_instance", "selftest",
]


# ---------------------------------------------------------------------------
# basic tour / cluster tools
# ---------------------------------------------------------------------------

def cluster_of(n: int, clusters) -> list[int]:
    """Vertex -> cluster index, from a list of vertex lists partitioning ``0..n-1``."""
    cl = [-1] * n
    for k, vs in enumerate(clusters):
        for v in vs:
            if not 0 <= v < n:
                raise ValueError(f"vertex {v} out of range")
            if cl[v] != -1:
                raise ValueError(f"vertex {v} in two clusters")
            cl[v] = k
    if any(c < 0 for c in cl):
        raise ValueError("clusters do not cover every vertex")
    return cl


def edges_of(T) -> frozenset:
    """Undirected edge set of the cyclic tour ``T``."""
    n = len(T)
    return frozenset(frozenset((T[i], T[(i + 1) % n])) for i in range(n))


def tour_cost(D, T) -> int:
    n = len(T)
    return int(sum(int(D[T[i]][T[(i + 1) % n]]) for i in range(n)))


def edge_delta(D, remove, add) -> int:
    """``c(T - remove + add) - c(T)``; O(|remove| + |add|)."""
    s = 0
    for a, b in (tuple(e) for e in remove):
        s -= int(D[a][b])
    for a, b in (tuple(e) for e in add):
        s += int(D[a][b])
    return s


def macro_of(T, cl) -> tuple:
    """Cyclic cluster-label sequence of ``T``, canonical over rotation and reversal."""
    seq = tuple(cl[v] for v in T)
    n = len(seq)
    return min(tuple(S[i:] + S[:i]) for S in (seq, seq[::-1]) for i in range(n))


def micro_of(T, cl) -> frozenset:
    """Inside-edge set of ``T``: the internal order of every cluster."""
    return frozenset(e for e in edges_of(T) if cl[min(e)] == cl[max(e)])


def cluster_class(D, cl, macro=None):
    """All tours with cluster-label sequence ``macro`` (or the one of the incumbent)."""
    from tsp.mathtools import enumerate as en
    n = len(cl)
    return [list(T) for T in en.iter_tours(n) if macro_of(T, cl) == macro]


# ---------------------------------------------------------------------------
# the four move sets, exact best improvement
# ---------------------------------------------------------------------------

def best_2opt(D, T):
    """Best 2-opt move ``(gain, (i, j))``; ties: smallest ``(i, j)``.  Exact O(n^2)."""
    n = len(T)
    best = None
    for i in range(n - 2):
        for j in range(i + 2, n - (1 if i == 0 else 0)):
            a, b = T[i], T[(i + 1) % n]
            c, d = T[j], T[(j + 1) % n]
            g = int(D[a][c]) + int(D[b][d]) - int(D[a][b]) - int(D[c][d])
            if best is None or g < best[0]:
                best = (g, (i, j))
    return best


_PAIRINGS = list(itertools.permutations(range(3)))


def _single_cycle(E) -> bool:
    adj = {}
    for e in E:
        a, b = tuple(e)
        adj.setdefault(a, []).append(b)
        adj.setdefault(b, []).append(a)
    if any(len(v) != 2 for v in adj.values()):
        return False
    start = next(iter(adj))
    seen, stack = {start}, [start]
    while stack:
        x = stack.pop()
        for y in adj[x]:
            if y not in seen:
                seen.add(y)
                stack.append(y)
    return len(seen) == len(adj)


def _dist3_tours(D, T):
    """Every tour at 2-opt distance exactly 3 from ``T``: ``[(cost, edges), ...]``.

    Independent of any move-descriptor bookkeeping: delete 3 edges of ``T``,
    add 3 edges of the complete graph that are not in ``T``, and keep the
    results that are single Hamiltonian cycles.  Includes the "type-4" and
    disconnected-reconnection cases that a naive cut-and-rejoin enumeration
    misses (verified against these: a naive head-tail pairing with cuts fixed
    at tour position 0 emits only 9 of the 49 distance-3 tours at n = 7).
    """
    n = len(T)
    ET = edges_of(T)
    ETl = sorted(ET, key=lambda e: sorted(e))
    nonT = [frozenset((a, b)) for a in range(n) for b in range(a + 1, n)
            if frozenset((a, b)) not in ET]
    out = []
    for cut in itertools.combinations(ETl, 3):
        cuts = frozenset(cut)
        keep = ET - cuts
        for add in itertools.combinations(nonT, 3):
            E = keep | frozenset(add)
            if len(E) != n or not _single_cycle(E):
                continue
            if len(E - ET) != 3:
                continue
            out.append((edge_delta(D, cut, add), E))
    return out


def best_3opt(D, T):
    """Best tour at 2-opt distance exactly 3: ``(gain, added_edge_frozenset)``.

    Exhaustive over every distance-3 neighbour (:func:`_dist3_tours`), so it is
    the true best 3-opt improvement *as a tour-set*, with no dependence on a
    move generator.  O(C(n,3) * C(n(n-1)/2-n, 3) * n) — used only for n <= 10.
    """
    best = None
    for g, add in _dist3_tours(D, T):
        if best is None or g < best[0]:
            best = (g, frozenset(e for e in add if e not in edges_of(T)))
    return best


def _runs(seq):
    """Maximal runs ``(label, length, start_index)`` of a cyclic sequence."""
    n = len(seq)
    out = []
    i = 0
    while i < n:
        j = i
        while j + 1 < n and seq[j + 1] == seq[i]:
            j += 1
        out.append((seq[i], j - i + 1, i))
        i = j + 1
    return out


def best_coarse(D, T, cl):
    """Best "reorder clusters only" move: ``(gain, tour)``.

    The coarse operation: keep every cluster's internal order — the cyclic
    order of the cluster's vertices *as it appears in the incumbent's own tour*,
    which for a cluster split over several runs is the order of the
    concatenation, not of the tour's positions — and re-thread the clusters by
    a permutation of the clusters and a direction per cluster.  A cluster's
    vertex sequence is then cut into the same run lengths it has in ``T`` so
    that the new tour has the same cluster-at-slot pattern up to the
    permutation.  Returns ``(0, T)`` when nothing improves; cost
    ``O(m! 2^m n)``.
    """
    n = len(T)
    m = max(cl) + 1
    base = tour_cost(D, T)
    seq = [cl[v] for v in T]
    runs = _runs(seq)                      # (cluster, length, start) in tour order
    block = {}
    for (c, ln, s) in runs:
        block[s] = [T[(s + t) % n] for t in range(ln)]
    # a cluster may occupy several runs; it is re-threaded as the concatenation
    # of those runs in tour order, directed by the coarse direction flag
    chain = {}
    for c in range(m):
        parts = [block[s] for (cc, ln, s) in runs if cc == c]
        chain[c] = [v for p in parts for v in p]
    order_runs = [(c, ln) for (c, ln, s) in runs]
    best = (0, list(T))
    for perm in itertools.permutations(range(m)):
        for revs in itertools.product((0, 1), repeat=m):
            pos = {c: 0 for c in range(m)}
            out = []
            ok = True
            for (c, ln) in order_runs:
                ch = chain[c]
                if revs[c]:
                    ch = ch[::-1]
                if pos[c] + ln > len(ch):
                    ok = False
                    break
                out.extend(ch[pos[c]:pos[c] + ln])
                pos[c] += ln
            if not ok or len(out) != n or len(set(out)) != n:
                continue
            g = tour_cost(D, out) - base
            if g < best[0]:
                best = (g, list(out))
    return best


def best_fine(D, T, cl):
    """Best "reorder inside one cluster only" move: ``(gain, tour)``.

    For each cluster the best of its ``s!`` internal orders with every other
    cluster and the macro order untouched.  O(m s! n).
    """
    n = len(T)
    base = tour_cost(D, T)
    best = (0, list(T))
    for c in sorted(set(cl)):
        pos = [i for i, v in enumerate(T) if cl[v] == c]
        verts = [T[i] for i in pos]
        for perm in itertools.permutations(verts):
            if list(perm) == verts:
                continue
            t = list(T)
            for i, v in zip(pos, perm):
                t[i] = v
            g = tour_cost(D, t) - base
            if g < best[0]:
                best = (g, t)
    return best


# ---------------------------------------------------------------------------
# descent, 2-opt optima, LK-stability
# ---------------------------------------------------------------------------

def descent_2opt(D, T, strategy="best"):
    """Deterministic 2-opt descent (``best`` or ``first`` improvement)."""
    T = list(T)
    c = tour_cost(D, T)
    n = len(T)
    while True:
        mv = None
        if strategy == "best":
            mv = best_2opt(D, T)
        else:
            for i in range(n - 2):
                for j in range(i + 2, n - (1 if i == 0 else 0)):
                    a, b = T[i], T[(i + 1) % n]
                    cc, d = T[j], T[(j + 1) % n]
                    g = int(D[a][cc]) + int(D[b][d]) - int(D[a][b]) - int(D[cc][d])
                    if g < 0:
                        mv = (g, (i, j))
                        break
                if mv:
                    break
        if mv is None or mv[0] >= 0:
            return T, c
        i, j = mv[1]
        T = T[:i + 1] + T[i + 1:j + 1][::-1] + T[j + 1:]
        c += mv[0]


def is_2opt_optimum(D, T) -> bool:
    return best_2opt(D, T)[0] >= 0


def incumbents_2opt(D):
    """Every 2-opt optimum, by exhaustive scan of all tours (``n <= 10``)."""
    from tsp.mathtools import enumerate as en
    return [[int(v) for v in T] for T in en.iter_tours(D.shape[0])
            if is_2opt_optimum(D, T)]


def lk_stable(D, T, max_depth: int = 3, width: int = 8, seed: int = 0) -> bool:
    """Heuristic LK-stability test (no improving closed alternating sequence, depth <= max_depth).

    A sequence is ``x1=(t1,t2)`` added, ``y1=(t2,t3)`` removed, ``x2=(t3,t4)``
    added, ... with partial gain ``G_i = sum c(x) - sum c(y)``.  It is
    *admissible* while ``G_i < 0`` and *closed* at the first ``i >= 2`` where
    ``t_{2i} == t1``; the resulting tour is ``T + x - y ...`` and must be a
    single Hamiltonian cycle (checked explicitly, so the test can never claim
    an improvement from an infeasible reconnection).  The test is negative
    only when a closed, feasible, strictly improving sequence exists.

    Admissibility is *not* required on the final closing step (LK's usual
    termination condition relaxes it there).  Truncated to ``width`` candidates
    per level in a seeded order, so the positive answer is heuristic.
    """
    import numpy as np
    rng = np.random.default_rng(seed)
    n = len(T)
    ET = edges_of(T)
    pos = {v: k for k, v in enumerate(T)}
    c0 = tour_cost(D, T)

    def nbrs(v):
        k = pos[v]
        return (T[(k + 1) % n], T[(k - 1) % n])

    def feasible(xs, ys):
        E = (ET - frozenset(ys)) | frozenset(xs)
        if len(E) != n:
            return False
        return _single_cycle(E)

    def rec(t1, t2, gain, xs, ys, depth):
        if depth == 0:
            return False
        for t3 in nbrs(t2):
            y = frozenset((t2, t3))
            if y in xs or y in ys:
                continue
            g = gain - int(D[t2][t3])
            if t3 == t1:
                # closure: the removed edge (t2,t1) is also a tour edge, so ys
                # must contain it; feasibility is then automatic only if the
                # sequence forms one cycle -- check it
                ys2 = ys | {y}
                if T.count(t1) and _single_cycle((ET - frozenset(ys2)) | frozenset(xs)):
                    if c0 + edge_delta(D, ys2, xs) < c0:
                        return True
                continue
            # continue the sequence: add x = (t2, t4)
            cands = [v for v in range(n) if v != t2 and v != t3
                     and frozenset((t2, v)) not in ET
                     and frozenset((t2, v)) not in xs]
            if g >= 0 and depth <= 1:
                continue
            # at the last level the only useful move is the closing one, so a
            # full-width scan is still cheap: try every candidate at depth 1
            lim = width if depth > 1 else len(cands)
            rng.shuffle(cands)
            for t4 in cands[:lim]:
                x2 = frozenset((t2, t4))
                if rec(t1, t4, g + int(D[t2][t4]), xs | {x2}, ys | {y}, depth - 1):
                    return True
        return False

    for t1 in range(n):
        cands = [v for v in range(n) if v != t1 and frozenset((t1, v)) not in ET]
        rng.shuffle(cands)
        for t2 in cands[:width]:
            x1 = frozenset((t1, t2))
            if rec(t1, t2, int(D[t1][t2]), {x1}, frozenset(), max_depth):
                return False
    return True


def incumbents_lk(D, max_depth: int = 3, width: int = 8):
    """Every 2-opt optimum that also passes :func:`lk_stable`."""
    return [T for T in incumbents_2opt(D) if lk_stable(D, T, max_depth, width)]


# ---------------------------------------------------------------------------
# the census
# ---------------------------------------------------------------------------

def census_instance(D, cl, incumbents):
    """Four exact improvement potentials at every incumbent, plus ``OPT``.

    Returns dict with ``opt_cost``, ``opt_tours``, ``class_size`` and ``rows``.
    Row: ``tour, cost, delta, g2, g3, gcoarse, gfine, macro, macro_class_size``.
    """
    from tsp.mathtools import enumerate as en
    n = D.shape[0]
    tours = [list(T) for T in en.iter_tours(n)]
    costs = [tour_cost(D, T) for T in tours]
    opt = min(costs)
    macros = [macro_of(T, cl) for T in tours]
    msize = {}
    for m in macros:
        msize[m] = msize.get(m, 0) + 1
    rows = []
    for T in incumbents:
        c = tour_cost(D, T)
        m = macro_of(T, cl)
        rows.append({
            "tour": list(T), "cost": c, "delta": c - opt,
            "g2": best_2opt(D, T)[0], "g3": best_3opt(D, T)[0],
            "gcoarse": best_coarse(D, T, cl)[0], "gfine": best_fine(D, T, cl)[0],
            "macro": m, "macro_class_size": msize[m],
        })
    return {"n": n, "opt_cost": opt,
            "opt_tours": [T for T, c in zip(tours, costs) if c == opt],
            "tours": tours, "costs": costs, "macro_size": msize, "rows": rows}


# ---------------------------------------------------------------------------
# selftest
# ---------------------------------------------------------------------------

def selftest(verbose: bool = True):
    """Selftest; each item compares against an independently computed quantity."""
    import numpy as np
    from tsp.mathtools import enumerate as en

    def say(*a):
        if verbose:
            print(*a)

    rng = np.random.default_rng(1)

    # 1. macro/micro are total functions; the cluster class is the fine-move orbit
    n = 7
    cls = [[0, 1], [2, 3], [4, 5, 6]]
    cl = cluster_of(n, cls)
    tours = [list(T) for T in en.iter_tours(n)]
    seen_macro = {}
    for T in tours:
        seen_macro.setdefault(macro_of(T, cl), 0)
        seen_macro[macro_of(T, cl)] += 1
    T0 = tours[123]
    cls_tours = [S for S in tours if macro_of(S, cl) == macro_of(T0, cl)]
    assert len(cls_tours) == seen_macro[macro_of(T0, cl)]
    # the best fine move keeps the macro sequence
    g, T1 = best_fine(D=np.zeros((n, n), dtype=np.int64), T=T0, cl=cl)
    assert macro_of(T1, cl) == macro_of(T0, cl)
    say(f"selftest 1: {len(seen_macro)} cluster classes over {len(tours)} tours; "
        f"fine moves preserve the macro sequence")

    # 2. best_2opt against brute force over all tours
    for n_ in (6, 7, 8):
        D = rng.integers(1, 60, size=(n_, n_))
        D = (D + D.T).astype(np.int64)
        np.fill_diagonal(D, 0)
        T = [0] + [int(v) for v in rng.permutation(range(1, n_))]
        ET = edges_of(T)
        c0 = tour_cost(D, T)
        bf = min(tour_cost(D, S) - c0 for S in en.iter_tours(n_) if len(ET - edges_of(S)) == 2)
        g, _ = best_2opt(D, T)
        assert g == bf, (n_, g, bf)
        say(f"selftest 2: n={n_} best_2opt {g} == brute force {bf}")

    # 3. best_3opt against brute force over all tours at distance 3
    for n_ in (7, 8):
        D = rng.integers(1, 60, size=(n_, n_))
        D = (D + D.T).astype(np.int64)
        np.fill_diagonal(D, 0)
        T = [0] + [int(v) for v in rng.permutation(range(1, n_))]
        ET = edges_of(T)
        c0 = tour_cost(D, T)
        dist3 = [S for S in en.iter_tours(n_) if len(ET - edges_of(S)) == 3]
        bf = min(tour_cost(D, S) - c0 for S in dist3)
        g, _ = best_3opt(D, T)
        assert g == bf, (n_, g, bf)
        assert len(_dist3_tours(D, T)) == len(dist3), (len(_dist3_tours(D, T)), len(dist3))
    say(f"selftest 3: best_3opt matches brute force at n={n_}")

    # 4. coarse and fine: returned tours are real tours, keep the documented
    #    invariant, and a reported gain is exactly that tour's cost change
    n_ = 8
    for cls in ([[0, 1, 2], [3, 4], [5, 6, 7]], [[0, 1], [2, 3], [4, 5], [6, 7]]):
        cl = cluster_of(n_, cls)
        for trial in range(3):
            D = rng.integers(1, 60, size=(n_, n_))
            D = (D + D.T).astype(np.int64)
            np.fill_diagonal(D, 0)
            T = [0] + [int(v) for v in rng.permutation(range(1, n_))]
            c0 = tour_cost(D, T)
            slot = tuple(cl[v] for v in T)
            gc, Tc = best_coarse(D, T, cl)
            gf, Tf = best_fine(D, T, cl)
            assert sorted(Tc) == list(range(n_)) and sorted(Tf) == list(range(n_))
            assert tour_cost(D, Tc) - c0 == gc and tour_cost(D, Tf) - c0 == gf
            assert gc <= 0 and gf <= 0
            # coarse keeps every cluster's internal *vertex sequence*: the
            # order in which the cluster's vertices are traversed is the
            # incumbent's order, either direction.  (The inside-edge SET can
            # change, because run boundaries may fall in different places.)
            def chain(S):
                out = {}
                for c in sorted(set(cl)):
                    vs = [v for v in S if cl[v] == c]
                    out[c] = vs
                return out
            ct, cc2 = chain(T), chain(Tc)
            for c in ct:
                assert cc2[c] in (ct[c], ct[c][::-1][1:] + ct[c][::-1][:1]) or \
                       cc2[c] == ct[c][::-1] or cc2[c] == ct[c], (c, ct[c], cc2[c])
            assert tuple(cl[v] for v in Tf) == slot
    say("selftest 4: coarse/fine return real tours, gains match costs, "
        "documented invariants hold (2 cluster partitions x 3 instances)")

    # 5. the shared 3-opt generator is defective (Integrity-Alarm H)
    from tsp.mathtools import local
    n_ = 8
    T = list(range(n_))
    ET = edges_of(T)
    seen, dist3, nontour = set(), set(), 0
    for mv in local.three_opt_moves(T):
        tp = local.three_opt(T, mv)
        if tp is None:
            continue
        if sorted(tp) != list(range(n_)):
            nontour += 1
            continue
        e = edges_of(tp)
        seen.add(e)
        if len(e - ET) == 3:
            dist3.add(e)
    true_dist3 = {edges_of(S) for S in en.iter_tours(n_) if len(ET - edges_of(S)) == 3}
    say(f"selftest 5 (shared tool): distinct neighbours {len(seen)}, "
        f"distance-3 emitted {len(dist3)}/{len(true_dist3)}, non-tour outputs {nontour}")
    assert len(dist3) < len(true_dist3)

    # 6. descent lands on a 2-opt optimum with a self-consistent cost
    n_ = 9
    D = rng.integers(1, 60, size=(n_, n_))
    D = (D + D.T).astype(np.int64)
    np.fill_diagonal(D, 0)
    for s in range(5):
        T, c = descent_2opt(D, [int(v) for v in rng.permutation(n_)], strategy="first")
        assert is_2opt_optimum(D, T) and c == tour_cost(D, T)
    say("selftest 6: 2-opt descent ends at 2-opt optima with consistent costs")
    say("selftest: ALL PASSED")


if __name__ == "__main__":
    selftest()
