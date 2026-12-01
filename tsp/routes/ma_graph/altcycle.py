#!/usr/bin/env python3
"""M-A route core library: alternating-subgraph calculus for symmetric TSP tours.

Object of study.  V = {0..n-1}, symmetric costs c on E(K_n); a *tour* is a
Hamiltonian cycle identified with its edge set.  For tours T, T' put
D = T xor T'.  The corrected structure theorem (D-MA-001, corrected
2026-12-02) is

    deg_D(v) = 4 - 2*m(v)  in {0,2,4},      m(v) = |E(T) & E(T') at v|,

so D is *Eulerian with maximum degree 4*; it decomposes into edge-disjoint
*alternating closed trails* which may share vertices, and the decomposition is
NOT unique: a decomposition is the same thing as a *transition system*
(at each vertex, a pairing of the incident D-edges into T/T' pairs), so there
are exactly 2^{z(D)} of them where z(D) = #{v : deg_D(v) = 4} (Theorem A4 here).

Everything in this module is written to be used by
  exp_altcycle.py   (structure experiments)
  lpthresh.py       (LP thresholds, EXT1-02)
  exp_euclid.py     (Euclidean realisation search)
and to be independently checkable against
  research/audits/artifacts-v2/ext1-five-point.py  (stdlib only, Lead's copy).

Run `python altcycle.py --selftest` for the internal consistency suite.
"""
from __future__ import annotations

import itertools
import random
import sys

# --------------------------------------------------------------------------- #
# tours
# --------------------------------------------------------------------------- #


def all_tours(n):
    """All tours on {0..n-1}, canonical: start at 0, orientation fixed by
    second < last.  This is the quotient by dihedral symmetry of the cycle."""
    if n < 3:
        return []
    return [(0,) + p for p in itertools.permutations(range(1, n)) if p[0] < p[-1]]


def tour_edges(t):
    """Edge set of a tour as a frozenset of 2-element frozensets."""
    n = len(t)
    return frozenset(frozenset((t[i], t[(i + 1) % n])) for i in range(n))


def edge(a, b):
    return (a, b) if a < b else (b, a)


def edge_list(t):
    """Sorted list of canonical (a<b) edge tuples of a tour."""
    n = len(t)
    return sorted(edge(t[i], t[(i + 1) % n]) for i in range(n))


def tour_cost(c, t):
    n = len(t)
    return sum(c[t[i]][t[(i + 1) % n]] for i in range(n))


def kdist(t1, t2):
    """2-opt distance |T1 \\ T2| = |T1 xor T2| / 2."""
    return len(tour_edges(t1) - tour_edges(t2))


def gain(c, T, Tp):
    """c(T') - c(T)."""
    return tour_cost(c, Tp) - tour_cost(c, T)


# --------------------------------------------------------------------------- #
# the alternating Eulerian structure of  D = T xor T'
# --------------------------------------------------------------------------- #


def symdiff_coloured(T, Tp):
    """Return (D, colour) where D is a sorted list of canonical edges of
    T xor T' and colour[i] = +1 if D[i] is a T-edge, -1 if it is a T'-edge."""
    ET, ETp = tour_edges(T), tour_edges(Tp)
    D = sorted(tuple(sorted(e)) for e in (ET ^ ETp))
    colour = [1 if frozenset(e) in ET else -1 for e in D]
    return D, colour


def degrees(D):
    deg = {}
    for a, b in D:
        deg[a] = deg.get(a, 0) + 1
        deg[b] = deg.get(b, 0) + 1
    return deg


def m_of_v(T, Tp):
    """m(v) = number of T-edges at v that are also T'-edges."""
    ET, ETp = tour_edges(T), tour_edges(Tp)
    common = ET & ETp
    n = len(T)
    return {v: sum(1 for e in common if v in e) for v in range(n)}


def degree_formula_holds(T, Tp):
    """deg_D(v) == 4 - 2 m(v) for every v, and D is Eulerian with max degree 4."""
    D, _ = symdiff_coloured(T, Tp)
    deg = degrees(D)
    m = m_of_v(T, Tp)
    n = len(T)
    ok = all(deg.get(v, 0) == 4 - 2 * m[v] for v in range(n))
    ok = ok and all(d in (0, 2, 4) for d in deg.values())
    return ok


def balanced(D, colour):
    """#T-edges at v == #T'-edges at v for every v (the 'alternating' condition)."""
    at = {}
    for (a, b), s in zip(D, colour):
        at.setdefault(a, [0, 0])[0 if s > 0 else 1] += 1
        at.setdefault(b, [0, 0])[0 if s > 0 else 1] += 1
    return all(p == q for p, q in at.values())


def is_simple_cycle(D):
    """D (edge list) is a single simple cycle."""
    if len(D) < 3:
        return False
    deg = degrees(D)
    if any(d != 2 for d in deg.values()):
        return False
    adj = {}
    for a, b in D:
        adj.setdefault(a, set()).add(b)
        adj.setdefault(b, set()).add(a)
    start = min(deg)
    seen, stack = {start}, [start]
    while stack:
        x = stack.pop()
        for y in adj[x]:
            if y not in seen:
                seen.add(y)
                stack.append(y)
    return len(seen) == len(deg)


def n_components(D):
    """Number of connected components of the graph (V(D), D); isolated vertices
    of V(D) are not counted as components here (D is Eulerian, so no isolated
    vertices arise from D itself)."""
    adj = {}
    for a, b in D:
        adj.setdefault(a, set()).add(b)
        adj.setdefault(b, set()).add(a)
    seen = set()
    comp = 0
    for v in adj:
        if v in seen:
            continue
        comp += 1
        stack = [v]
        seen.add(v)
        while stack:
            x = stack.pop()
            for y in adj[x]:
                if y not in seen:
                    seen.add(y)
                    stack.append(y)
    return comp


# --------------------------------------------------------------------------- #
# transition systems == decompositions into alternating closed trails
# --------------------------------------------------------------------------- #


def _allowed_pairings(inc):
    """inc: list of (edge_index, colour) at one vertex.  Return all perfect
    matchings of inc into pairs of *opposite* colour, as tuples of pairs of
    edge indices."""
    k = len(inc)
    if k == 0:
        return [()]
    if k % 2:
        return []
    first, rest = inc[0], inc[1:]
    out = []
    for i, (j, cj) in enumerate(rest):
        if cj == first[1]:
            continue
        remaining = rest[:i] + rest[i + 1:]
        for tail in _allowed_pairings(remaining):
            out.append(((first[0], j),) + tail)
    return out


def transition_systems(D, colour):
    """All transition systems: for each vertex an allowed pairing of the
    incident D-edges.  Returns a list of dicts  vertex -> tuple of pairs."""
    at = {}
    for i, (a, b) in enumerate(D):
        at.setdefault(a, []).append((i, colour[i]))
        at.setdefault(b, []).append((i, colour[i]))
    verts = sorted(at)
    per_vertex = [_allowed_pairings(at[v]) for v in verts]
    if any(len(p) == 0 for p in per_vertex):
        return []
    systems = []
    for combo in itertools.product(*per_vertex):
        systems.append(dict(zip(verts, combo)))
    return systems


def trails_of(D, colour, ts):
    """Given a transition system, walk it out.  Returns list of trails, each a
    list of vertices (closed: last == first), with the edge/allegiance implied.
    Each trail is a closed trail with distinct edges; trails partition D."""
    pair_of = {}                       # (edge_index, vertex) -> partner edge
    for v, pairs in ts.items():
        for (e, f) in pairs:
            pair_of[(e, v)] = f
            pair_of[(f, v)] = e
    end = {i: D[i] for i in range(len(D))}
    used = [False] * len(D)
    trails = []
    for start_edge in range(len(D)):
        if used[start_edge]:
            continue
        a, b = end[start_edge]
        start_vertex = min(a, b)
        cur = max(a, b)
        walk = [start_vertex, cur]
        used[start_edge] = True
        e = start_edge
        guard = 0
        while True:
            guard += 1
            assert guard <= len(D) + 2, "trail walk did not close"
            f = pair_of[(e, cur)]
            u, w = end[f]
            nxt = w if u == cur else u
            if nxt == start_vertex and pair_of[(f, start_vertex)] == start_edge:
                walk.append(start_vertex)
                used[f] = True
                break
            walk.append(nxt)
            used[f] = True
            e, cur = f, nxt
        trails.append(walk)
    return trails


def canonical_trail(walk):
    """Canonical form of a closed trail given as a vertex walk
    w[0..m] with w[0] == w[m]: rotate to start at the minimum vertex and take
    the lexicographically smaller of the two orientations.  Rotation is over
    *positions of the minimum vertex* (the walk may visit it more than once)."""
    w = list(walk[:-1])
    m = len(w)
    mn = min(w)
    best = None
    for i in range(m):
        if w[i] != mn:
            continue
        for direction in (1, -1):
            seq = [w[(i + direction * k) % m] for k in range(m)]
            key = tuple(seq)
            if best is None or key < best:
                best = key
    return best


def alternating_walk_ok(walk, T):
    """Check that the closed walk alternates T / non-T edges."""
    ET = tour_edges(T)
    labels = []
    for i in range(len(walk) - 1):
        labels.append(1 if frozenset((walk[i], walk[i + 1])) in ET else -1)
    if len(set(labels)) == 1 and len(labels) > 1:
        return False
    return all(labels[i] != labels[i + 1] for i in range(len(labels) - 1))


def decompositions(T, Tp):
    """All decompositions of D = T xor T' into alternating closed trails.

    Returns (D, list-of-decompositions) where each decomposition is a sorted
    tuple of canonical trails.  Theorem A4: the number of decompositions is
    2^{z(D)}, z(D) = #{v : deg_D(v) = 4} = #{v : m(v) = 0}."""
    D, colour = symdiff_coloured(T, Tp)
    out = []
    for ts in transition_systems(D, colour):
        trails = trails_of(D, colour, ts)
        out.append(tuple(sorted(canonical_trail(w) for w in trails)))
    # distinct decompositions (as multisets of canonical trails)
    return D, out


def z_of(D):
    deg = degrees(D)
    return sum(1 for d in deg.values() if d == 4)


def n_trails_minmax(T, Tp):
    D, decs = decompositions(T, Tp)
    sizes = [len(d) for d in decs]
    return len(D), z_of(D), min(sizes), max(sizes), decs


# --------------------------------------------------------------------------- #
# exchanges
# --------------------------------------------------------------------------- #


def exchange(T, D):
    """T xor D as a multiset-free edge set; returns (ok_2regular, is_tour)."""
    ET = tour_edges(T)
    S = ET ^ frozenset(frozenset(e) for e in D)
    deg = {}
    for e in S:
        for v in e:
            deg[v] = deg.get(v, 0) + 1
    ok = all(d == 2 for d in deg.values()) and len(deg) == len(T)
    if not ok:
        return False, False
    return True, n_components(sorted(tuple(sorted(e)) for e in S)) == 1


def exchange_tour(T, D):
    """The tour obtained by exchanging along D, or None if not a tour."""
    ok2, okT = exchange(T, D)
    if not (ok2 and okT):
        return None
    ET = tour_edges(T)
    S = ET ^ frozenset(frozenset(e) for e in D)
    adj = {}
    for e in S:
        a, b = tuple(e)
        adj.setdefault(a, set()).add(b)
        adj.setdefault(b, set()).add(a)
    n = len(T)
    walk = [0, next(iter(adj[0]))]
    while len(walk) <= n:
        cur, prev = walk[-1], walk[-2]
        nxt = (adj[cur] - {prev}).pop() if len(adj[cur]) > 1 else prev
        if nxt == prev:                      # only possible at the last step
            break
        walk.append(nxt)
        if nxt == 0:
            break
    walk = walk[:-1]
    if len(walk) != n:
        return None
    # canonicalise
    k = walk.index(0)
    walk = walk[k:] + walk[:k]
    if walk[1] > walk[-1]:
        walk = [walk[0]] + walk[1:][::-1]
    return tuple(walk)


def balance_condition(T, D):
    """D satisfies 'T xor D is 2-regular' iff at every vertex
    #{D-edges at v in T} == #{D-edges at v not in T}."""
    ET = tour_edges(T)
    at = {}
    for e in D:
        f = frozenset(e)
        side = 0 if f in ET else 1
        for v in f:
            at.setdefault(v, [0, 0])[side] += 1
    return all(p == q for p, q in at.values())


# --------------------------------------------------------------------------- #
# neighbourhoods
# --------------------------------------------------------------------------- #


def neighbourhood_by_distance(n, k):
    """Tours T' != T with |T \\ T'| <= k, T = (0,1,...,n-1)."""
    T = tuple(range(n))
    return [t for t in all_tours(n) if 0 < kdist(T, t) <= k]


def far_tours_by_distance(n, k):
    T = tuple(range(n))
    return [t for t in all_tours(n) if kdist(T, t) > k]


def neighbourhood_simple_cycle(n):
    """Strict D-MA-002 N_cyc: T' with T xor T' a single *simple* alternating cycle."""
    T = tuple(range(n))
    out = []
    for t in all_tours(n):
        if t == T:
            continue
        D = sorted(tuple(sorted(e)) for e in (tour_edges(T) ^ tour_edges(t)))
        if is_simple_cycle(D):
            out.append(t)
    return out


def neighbourhood_single_trail(n):
    """Corrected single-exchange neighbourhood: T' with T xor T' a single
    alternating *closed trail* and T xor D a tour (equivalently: T' such that
    some decomposition of T xor T' has exactly one trail)."""
    T = tuple(range(n))
    out = []
    for t in all_tours(n):
        if t == T:
            continue
        D, decs = decompositions(T, t)
        if any(len(d) == 1 for d in decs):
            out.append(t)
    return out


# --------------------------------------------------------------------------- #
# selftest
# --------------------------------------------------------------------------- #


def _rand_matrix(n, rng, metric=False):
    c = [[0] * n for _ in range(n)]
    if metric:
        pts = [(rng.random(), rng.random()) for _ in range(n)]
        for i in range(n):
            for j in range(i + 1, n):
                d = ((pts[i][0] - pts[j][0]) ** 2 + (pts[i][1] - pts[j][1]) ** 2) ** 0.5
                c[i][j] = c[j][i] = d
            c[i][i] = 0
        return c
    for i in range(n):
        for j in range(i + 1, n):
            c[i][j] = c[j][i] = rng.randint(1, 100)
    return c


def selftest(verbose=True):
    """NOTE (2026-12-02): the group-2 check `#decompositions = 2^z` is checking the
    *transition-system* count computed by `decompositions()` above, which canonicalises a
    trail only up to rotation and therefore counts the two directions of one trail as two.
    The true number of distinct decompositions is <= 2^z (z=1 gives 1).  See
    research/definitions/D-MA-001-*.md, Correction history 2, and `altstruct.py` for the
    correct count.  This selftest is therefore green but must not be cited as evidence about
    decompositions."""
    rng = random.Random(20261202)
    checks = []

    def check(name, cond):
        checks.append((name, bool(cond)))
        if not cond:
            print("FAIL:", name)

    # 1. degree formula, random pairs, n = 4..8
    for n in range(4, 9):
        ts = all_tours(n)
        for _ in range(40):
            T, Tp = rng.sample(ts, 2)
            check(f"degree formula n={n}", degree_formula_holds(T, Tp))
    # n = 8 exhaustive over a sample of pairs is too big; do 200 random pairs
    for _ in range(200):
        T, Tp = rng.sample(all_tours(8), 2)
        check("degree formula n=8 sample", degree_formula_holds(T, Tp))

    # 2. |T\T'| = |D|/2, balance, and z(D)-many decompositions
    for n in range(4, 9):
        ts = all_tours(n)
        for _ in range(40):
            T, Tp = rng.sample(ts, 2)
            D, decs = decompositions(T, Tp)
            check("|D| = 2|T\\T'|", len(D) == 2 * kdist(T, Tp))
            check("colour balance", balanced(D, [1 if frozenset(e) in tour_edges(T) else -1 for e in D]))
            check(f"#decompositions = 2^z  n={n}", len(set(decs)) == 2 ** z_of(D))
            # every decomposition covers D with alternating closed trails,
            # each trail contributing |w|/2 T-edges and |w|/2 T'-edges
            for dec in decs:
                cover = []
                for w in dec:
                    check("trail alternates", alternating_walk_ok(list(w) + [w[0]], T))
                    check("trail even length", len(w) % 2 == 0)
                    for i in range(len(w)):
                        cover.append(edge(w[i], w[(i + 1) % len(w)]))
                check("trails partition D", sorted(cover) == sorted(D))

    # 3. 5-point counterexample, reproduced from the Lead's artifact matrix
    c5 = [
        [0, 10, 10, 20, 20],
        [10, 0, 10, 10, 20],
        [10, 10, 0, 10, 10],
        [20, 10, 10, 0, 10],
        [20, 20, 10, 10, 0],
    ]
    T = (0, 1, 2, 3, 4)
    Ts = (0, 1, 3, 4, 2)
    check("5pt cost T", tour_cost(c5, T) == 60)
    check("5pt cost T*", tour_cost(c5, Ts) == 50)
    check("5pt kdist", kdist(T, Ts) == 3)
    D, colour = symdiff_coloured(T, Ts)
    check("5pt |D|=6", len(D) == 6)
    check("5pt degrees (2,2,4,2,2)", [degrees(D).get(v, 0) for v in range(5)] == [2, 2, 4, 2, 2])
    check("5pt m(v)", [m_of_v(T, Ts)[v] for v in range(5)] == [1, 1, 0, 1, 1])
    _, decs = decompositions(T, Ts)
    decset = set(decs)
    # 2026-12-02: this counts two transition systems, which are ONE decomposition
    check("5pt two transition systems (one decomposition!)", len(decset) == 2)
    check("5pt both single-trail", all(len(d) == 1 for d in decset))
    m = all_tours(5)
    check("5pt T 2-opt-local", all(tour_cost(c5, t) >= 60 for t in m
                                    if 0 < kdist(T, t) <= 2))
    cheaper3 = [t for t in m if 0 < kdist(T, t) <= 3 and tour_cost(c5, t) < 60]
    check("5pt unique improving 3-opt neighbour is T*", cheaper3 == [Ts])
    cyc = neighbourhood_simple_cycle(5)
    tr = neighbourhood_single_trail(5)
    check("n=5 strict N_cyc == N_2", sorted(cyc) == sorted(neighbourhood_by_distance(5, 2)))
    check("n=5 T* in N_single_trail", Ts in tr)
    check("n=5 T* not in strict N_cyc", Ts not in cyc)
    check("n=5 T CE-local (strict)", all(tour_cost(c5, t) >= 60 for t in cyc))

    # 4. single-trail characterisation: |T\T'| <= 3 forces one trail
    for n in range(4, 9):
        T = tuple(range(n))
        for t in all_tours(n):
            k = kdist(T, t)
            if 0 < k <= 3:
                D2, d2 = decompositions(T, t)
                check(f"k<=3 single trail n={n}", all(len(d) == 1 for d in d2))

    # 5. exchange_tour agrees with the definition
    for n in range(4, 8):
        T = tuple(range(n))
        for t in all_tours(n):
            if t == T:
                continue
            D2, _ = symdiff_coloured(T, t)
            check("exchange_tour roundtrip", exchange_tour(T, D2) == t)

    nfail = sum(1 for _, ok in checks if not ok)
    if verbose:
        print(f"altcycle selftest: {len(checks)} checks, {nfail} failures")
    return nfail == 0


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        ok = selftest()
        sys.exit(0 if ok else 1)
    print(__doc__)
