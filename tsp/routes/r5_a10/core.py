"""A10 independent re-derivation toolkit (auditor code; not an author's tool).

Nothing here imports any Round-5 route lab or `tsp.mathtools.*`.  Everything is
re-derived from the definitions in this file.

Conventions (stated once, used everywhere):
  * A *tour* on vertex set {0..n-1} is an undirected Hamiltonian cycle stored as
    a frozenset of edges (each edge a frozenset of 2 vertices).  Tour reversal
    equivalence and multiple optima are therefore structural, not patched.
  * DISTANCE CONVENTION: integers / exact rationals, exactly as given.  No
    rounding.  `manhattan_rect` uses L1 distances of integer lattice points.
  * `R(F)` = P(T is optimal) for a family F of tours, T ~ uniform over the
    optimal tours (the programme's softmax zero-temperature limit).
  * When the optimality region is a single tour, R is 0/1-valued (School A:
    "geometry of the polytope of tours"); when it is a face of dimension >= 1,
    R is the share of that face.
"""
import itertools
from fractions import Fraction

INF = float("inf")


# ------------------------------------------------------------------ tours
def all_tours(n):
    """All undirected Hamiltonian cycles on 0..n-1 (each exactly once)."""
    out = set()
    for perm in itertools.permutations(range(1, n)):
        p = (0,) + perm
        if p[1] > p[-1]:          # kill orientation duplicates
            continue
        cyc = frozenset(frozenset((p[i], p[(i + 1) % n])) for i in range(n))
        out.add(cyc)
    return sorted(out, key=lambda s: sorted(tuple(sorted(e)) for e in s))


def edges_of(n):
    return [frozenset(e) for e in itertools.combinations(range(n), 2)]


def cost(t, w):
    return sum(w[e] for e in t)


def vertex_seq_from_tour(t):
    """Deterministic cyclic vertex sequence starting at the smallest vertex."""
    adj = {}
    for e in t:
        a, b = tuple(e)
        adj.setdefault(a, []).append(b)
        adj.setdefault(b, []).append(a)
    n = len(adj)
    start = min(adj)
    assert all(len(adj[v]) == 2 for v in adj), "degree != 2"
    seq = [start]
    prev, cur = start, adj[start][0]
    while cur != start:
        seq.append(cur)
        prev, cur = cur, [v for v in adj[cur] if v != prev][0]
    assert len(seq) == n, (len(seq), n)
    return seq


# ------------------------------------------------------------------ instances
def manhattan_rect(a, b):
    """Rectangle corners as integer lattice points; labels are the L1 *cells*
    (sub-rectangles), which is what "a and b" means for the derived formula.

    [x0,x1] x [y0,y1] with x1-x0 = a, y1-y0 = b.  Returns (names, coords, d).
    """
    names = [(0, 0), (1, 0), (0, 1), (1, 1)]  # (ix, iy) in {0,1}^2
    coords = {nm: (nm[0] * a, nm[1] * b) for nm in names}
    d = {}
    for u, v in itertools.combinations(names, 2):
        d[frozenset((u, v))] = abs(coords[u][0] - coords[v][0]) + abs(coords[u][1] - coords[v][1])
    return names, coords, d


def named_tour_cost(t, d):
    return sum(d[e] for e in t)


def optima(n, w):
    """All optimal tours (as a sorted list) plus their common cost."""
    best, arg = INF, []
    for t in all_tours(n):
        c = cost(t, w)
        if c < best:
            best, arg = c, [t]
        elif c == best:
            arg.append(t)
    return best, arg


def R_of(n, w, family):
    """Exact R(F): fraction of optimal tours that lie in `family` (a set of
    tours).  Returns a Fraction in [0,1]."""
    best, arg = optima(n, w)
    hit = [t for t in arg if t in family]
    return Fraction(len(hit), len(arg))


def dep_matrix(n, w):
    """Dep(F, G) = min_{x in F} cost(x) - min_{x in G} cost(x)  (G optimal-free
    version: here both are tour families, so dep is just cost difference of
    their minima) -- returns matrix over tours."""
    ts = all_tours(n)
    c = {t: cost(t, w) for t in ts}
    return {a: {b: c[a] - c[b] for b in ts} for a in ts}
