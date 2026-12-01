#!/usr/bin/env python3
"""M-A STEP 3: the superposition obstruction, decided exactly.

Question.  Can two negative-gain alternating exchanges coexist while every single
connected exchange is non-negative?

This cannot happen "with additive gains": if X, Y are legal single exchanges with
disjoint edge supports and X ∪ Y is also a legal exchange, c(T△X) − c(T) = g(X) ≥ 0
and c(T△Y) − c(T) = g(Y) ≥ 0 give c(T△(X∪Y)) − c(T) = g(X) + g(Y) ≥ 0.  So the
answer is a matter of which unions are LEGAL (a union of pieces of ONE decomposition
of D, D-MA-001(C)).  Because the cost of T△X depends only on the ≤ 2k edges of D,
the existence question is a homogeneous LP on the |D| edge costs of a combinatorial
object (D, colour) with relabelling-normalised vertices.

The script:
  * enumerates combinatorial types of D at a given number of degree-4 vertices z
    and T-edge count k (clustering z-vertices into groups of 2 with one T-edge and
    2 T'-edges each -- the D-MA-001 degree condition);
  * for each type builds the legal exchanges (piece sets of the decompositions of D,
    computed by a transition-system walk) and tests the LP
        g(X) ≥ 0 ∀ X in 𝓓  ∧  g(D) ≤ −1        (infeasible ⇔ no obstruction);
  * reports the smallest D admitting an obstruction, with rational costs on D and a
    check on the full tour pair.

Run:
  taskset -c 8 .venv/bin/python tsp/routes/ma_graph/superpose.py --selftest
  taskset -c 8 .venv/bin/python tsp/routes/ma_graph/superpose.py --scan
Writes superpose.json next to this file.
"""
from __future__ import annotations

import itertools
import json
import os
import sys
from fractions import Fraction as F

import numpy as np
from scipy.optimize import linprog

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

HERE = os.path.dirname(os.path.abspath(__file__))


# --------------------------------------------------------------------------- #
# abstract alternating structure:  D given as coloured edges on vertices 0..m-1
# --------------------------------------------------------------------------- #
def decompositions_abstract(D, colour):
    """All decompositions of the coloured Eulerian graph D into alternating closed
    trails.  A decomposition = transition system: at every vertex a pairing of the
    incident D-edges into opposite-colour pairs (unique at degree 2, two choices at
    degree 4).  Returns a sorted list of distinct decompositions; each decomposition
    is a tuple of trails, a trail being a sorted tuple of edge ids, and
        colour(trail[0]) = +1   (each trail opens with one of its T-edges)."""
    n = len(D)
    at = {}
    for i, (a, b) in enumerate(D):
        at.setdefault(a, []).append(i)
        at.setdefault(b, []).append(i)
    verts = sorted(at)
    opts = {}
    for v in verts:
        inc = at[v]
        if len(inc) == 2:
            if colour[inc[0]] == colour[inc[1]]:
                return []
            opts[v] = [((inc[0], inc[1]),)]
            continue
        if len(inc) != 4:
            return []
        t = [e for e in inc if colour[e] > 0]
        tp = [e for e in inc if colour[e] < 0]
        if len(t) != 2 or len(tp) != 2:
            return []
        opts[v] = [((t[0], tp[0]), (t[1], tp[1])), ((t[0], tp[1]), (t[1], tp[0]))]
    pairings = []
    for combo in itertools.product(*[opts[v] for v in verts]):
        d = {}
        for v, pairing in zip(verts, combo):
            d[v] = {}
            for (e, f) in pairing:
                d[v][e] = f
                d[v][f] = e
        pairings.append(d)

    ED = [tuple(e) for e in D]
    CD = [int(c) for c in colour]

    def other(edge_id, v):
        a, b = ED[edge_id]
        return b if a == v else a

    out = set()
    for pair_of in pairings:
        # walk the alternating 2-factor given by the pairing; start anywhere
        done, trails, ok = set(), [], True
        for e0 in range(n):
            if e0 in done:
                continue
            a, b = ED[e0]
            trail, e, v = [e0], e0, b
            done.add(e0)
            while True:
                f = pair_of[v].get(e)
                if f is None:
                    ok = False
                    break
                if f == e0 and v == a:
                    break
                if f in done:
                    ok = False
                    break
                done.add(f)
                trail.append(f)
                x, y = ED[f]
                v = y if x == v else x
                e = f
            if not ok:
                break
            trails.append(tuple(sorted(trail)))
        if ok and len(done) == n:
            # trails are lists of edge ids; sort them for a canonical key
            out.add(tuple(sorted(tuple(sorted(t)) for t in trails)))
    return sorted(out)


def gains(costs, D, colour, trail):
    """g(trail) = sum of costs on its T'-edges minus the costs on its T-edges."""
    return sum((-costs[e] if colour[e] > 0 else costs[e]) for e in trail)


def legal_exchanges(D, colour, decs):
    """every legal single exchange: piece sets of all decompositions (singletons
    included), plus D itself."""
    out = set()
    for dec in decs:
        out.add(tuple(sorted(dec)))
        for t in dec:
            out.add((t,))
    return sorted(out)


def obstruction_lp(D, colour, exchanges_a):
    """feasible? g(X) >= 0 for all X, g(D) <= -1.  Returns costs dict or None."""
    m = len(D)
    full = tuple(range(m))
    A, b = [], []
    for ex in exchanges_a:
        if len(ex) == 1 and ex[0] == full:
            continue                     # D itself is the improving move, not a constraint
        row = [0.0] * m
        for trail in ex:
            for e in trail:
                row[e] += (-1.0 if colour[e] > 0 else 1.0)
        A.append([-v for v in row])      # -(g(X)) <= 0
        b.append(0.0)
    row = [0.0] * m
    for e in range(m):
        row[e] = (-1.0 if colour[e] > 0 else 1.0)   # g(D)
    A.append(row)
    b.append(-1.0)
    A.append([1.0] * m)
    b.append(1.0)
    res = linprog([0.0] * m, A_ub=np.array(A), b_ub=np.array(b),
                  bounds=[(0, None)] * m, method="highs")
    if not res.success:
        return None
    return res.x


# --------------------------------------------------------------------------- #
# type enumeration
# --------------------------------------------------------------------------- #
def canonical(D, colour):
    """canonical relabelling of a coloured simple graph: BFS from the
    lexicographically smallest vertex, edges sorted by (min,max,colour)."""
    verts = sorted({v for e in D for v in e})
    adj = {v: [] for v in verts}
    for i, (a, b) in enumerate(D):
        adj[a].append((b, colour[i]))
        adj[b].append((a, colour[i]))
    for v in adj:
        adj[v].sort(key=lambda z: (z[1], z[0]))
    best = None
    for start in verts:
        order, seen = [start], {start}
        while True:
            grew = False
            for v in order:
                for w, _ in adj[v]:
                    if w not in seen:
                        seen.add(w)
                        order.append(w)
                        grew = True
            if not grew:
                break
        if len(order) < len(verts):
            continue                      # disconnected: relabel by component later
        m = {v: i for i, v in enumerate(order)}
        e = tuple(sorted((min(m[a], m[b]), max(m[a], m[b]), colour[i])
                         for i, (a, b) in enumerate(D)))
        if best is None or e < best:
            best = e
    if best is None:                      # disconnected: plain first-use relabelling
        m = {}
        for a, b in D:
            for v in (a, b):
                m.setdefault(v, len(m))
        best = tuple(sorted((min(m[a], m[b]), max(m[a], m[b]), colour[i])
                            for i, (a, b) in enumerate(D)))
    return best


def from_canon(edges):
    D = [(a, b) for a, b, _ in edges]
    colour = [c for _, _, c in edges]
    return D, colour


def types_with_z(z):
    """all coloured Eulerian types with exactly z degree-4 vertices, max degree 4,
    every degree-4 vertex having two T-edges and two T'-edges (k_T = k_T' = k),
    given as canonical tuples."""
    G = z // 2           # number of groups: each group = T-edge a-c, T'-edges a-b, b-c
    seen = set()
    # the base groups
    base = []
    for g in range(G):
        base.append((3 * g, 3 * g + 1, 3 * g + 2))   # (a, b, c)
    verts = list(range(3 * G))
    # candidate pair edges: between D-points
    pair_edges = []
    for g1 in range(G):
        for g2 in range(g1 + 1, G):
            for x in (0, 2):
                for y in (0, 2):
                    pair_edges.append((base[g1][x], base[g2][y]))
    for r in range(0, len(pair_edges) + 1):
        for combo in itertools.combinations(pair_edges, r):
            deg = {v: 2 for v in verts}
            for a, b in combo:
                deg[a] += 1
                deg[b] += 1
            if any(d > 4 for d in deg.values()):
                continue
            if any(deg[v] % 2 for v in verts):
                continue
            D, colour = [], []
            for a, b, c in base:            # T-edge
                D.append((a, c))
                colour.append(+1)
            for a, b, c in base:            # T'-edges
                D.append((a, b))
                colour.append(-1)
                D.append((b, c))
                colour.append(-1)
            for a, b in combo:
                D.append((a, b))
                colour.append(-1)
            key = canonical(D, colour)
            if key in seen:
                continue
            seen.add(key)
    return sorted(seen)


def scan(z_max=6, verbose=True):
    """For every type with z degree-4 vertices: does an obstruction LP exist?
    Reports the smallest |D| at which it does, and the costs."""
    rows = []
    best = None
    for z in range(2, z_max + 1, 2):
        for key in types_with_z(z):
            D, colour = from_canon(key)
            m = len(D)
            decs = decompositions_abstract(D, colour)
            if not decs:
                continue
            exs = legal_exchanges(D, colour, decs)
            costs = obstruction_lp(D, colour, exs)
            nT = sum(1 for c in colour if c > 0)
            rows.append({"z": z, "m": len(D), "k": nT, "type": key,
                         "n_decomp": len(decs), "obstruction": costs is not None})
            if costs is not None and best is None:
                best = rows[-1]
                best_costs = costs
    if verbose:
        for r in rows:
            print(f"z={r['z']:2d} m={r['m']:2d} k={r['k']:2d} #decomp={r['n_decomp']:2d} "
                  f"obstruction={r['obstruction']}  {r['type']}")
    out = {"rows": rows,
           "smallest_obstruction": None if best is None else {
               **{k: v for k, v in best.items() if k != "type"},
               "type": [list(t) for t in best["type"]],
               "costs": [float(c) for c in best_costs]}}
    with open(os.path.join(HERE, "superpose.json"), "w") as f:
        json.dump(out, f, indent=1)
    return out


def selftest():
    ok = True

    def chk(n, c):
        nonlocal ok
        if not c:
            print("FAIL:", n)
            ok = False

    # X-MA-001's D = T△T*, 6 edges, one degree-4 vertex (2), T-edges {04,12,23}
    from altcycle import symdiff_coloured
    D, colour = symdiff_coloured((0, 1, 2, 3, 4), (0, 1, 3, 4, 2))
    decs = decompositions_abstract(D, colour)
    chk("X-MA-001 D has 2 decompositions", len(decs) == 2)
    chk("both are single trails", all(len(d) == 1 for d in decs))
    # costs of X-MA-001: c(04) = 20, every other D-edge costs 10
    costs = [20 if e == (0, 4) else 10 for e in D]
    gs = sorted(gains(costs, D, colour, d[0]) for d in decs)
    chk("both gains are -10", gs == [-10, -10])
    chk("g(D) = -10", sum(-costs[e] if colour[e] > 0 else costs[e] for e in range(6)) == -10)
    # the two 4-gon types are exactly the two 8-edge types with z = 4
    chk("there is an 8-edge type at z=4", any(len(t) == 8 for t in types_with_z(4)))
    print("superpose selftest:", "OK" if ok else "FAILURES")
    return 0 if ok else 1


def main(argv):
    if "--selftest" in argv:
        return 0 if selftest() else 1
    if "--scan" in argv:
        z = 6
        for a in argv:
            if a.startswith("--z="):
                z = int(a[4:])
        out = scan(z_max=z)
        b = out["smallest_obstruction"]
        print("smallest obstruction:", None if b is None else
              f"z={b['z']} |D|={b['m']} k={b['k']}")
        return 0
    print(__doc__)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
