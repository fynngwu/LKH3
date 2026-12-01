#!/usr/bin/env python3
"""Independent reproduction script for X-MA-001 (5-point metric instance).

Everything is recomputed from the matrix alone, with exact integers where the
quantity is rational, and written to repro_ext1.json.  Stdlib only (no numpy) so
that it can be run as an independent check of the Lead's artifact
research/audits/artifacts-v2/ext1-five-point.{py,json}.

Run:  taskset -c 8 .venv/bin/python tsp/routes/ma_graph/repro_ext1.py --repro
"""
from __future__ import annotations

import itertools
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

C5 = [
    [0, 10, 10, 20, 20],
    [10, 0, 10, 10, 20],
    [10, 10, 0, 10, 10],
    [20, 10, 10, 0, 10],
    [20, 20, 10, 10, 0],
]
T5 = (0, 1, 2, 3, 4)
TS5 = (0, 1, 3, 4, 2)


def tours(n):
    return [(0,) + p for p in itertools.permutations(range(1, n)) if p[0] < p[-1]]


def edges(t):
    n = len(t)
    return frozenset(frozenset((t[i], t[(i + 1) % n])) for i in range(n))


def cost(c, t):
    n = len(t)
    return sum(c[t[i]][t[(i + 1) % n]] for i in range(n))


def kdist(a, b):
    return len(edges(a) - edges(b))


def degrees(D):
    d = {}
    for e in D:
        for v in e:
            d[v] = d.get(v, 0) + 1
    return d


def is_simple_cycle(D):
    d = degrees(D)
    return bool(D) and all(v == 2 for v in d.values()) and len(d) == len(D)


def alt_decompositions(T, Tp, n):
    """Brute force: all decompositions of D=T△T' into closed alternating trails.
    Enumerated as closed alternating walks that use every edge exactly once."""
    ET = edges(T)
    D = [tuple(sorted(e)) for e in (ET ^ edges(Tp))]
    col = {e: (1 if frozenset(e) in ET else -1) for e in D}
    adj = {}
    for e in D:
        for v in e:
            adj.setdefault(v, []).append(e)
    found = set()
    degD = degrees(D)

    def walk(path, used, cur, parity, start):
        """extend the alternating closed walk (path[-1] = cur) by an edge of
        colour `parity`, closing at path[0] only after every edge is used."""
        for e in adj[cur]:
            if e in used or col[e] != parity:
                continue
            nx = e[1] if e[0] == cur else e[0]
            if nx == start:
                if len(used) + 1 == len(D):
                    w = path[:-1]
                    m = len(w)
                    mn = min(w)
                    found.add(min(tuple(w[(i + d * k) % m] for k in range(m))
                                  for i in range(m) if w[i] == mn for d in (1, -1)))
                continue
            # A closed trail carries each of its vertices an even number of
            # incident edges: every edge of an alternating closed trail is followed
            # by an opposite-colour edge.  Hence its edge set is an alternating
            # cycle C, possibly followed by an alternating cycle at each of the
            # vertices of C where it was "opened" (K_5 has no doubled edges, so a
            # vertex carries at most 2 cycles).  Consequence used here: every
            # vertex of D is visited at most deg_D(v)/2 + 1 times.
            if path.count(nx) > degD.get(nx, 0) // 2:
                continue
            used = used | {e}          # copy: both `used` and `path` must be
            walk(path + [nx], used, nx, -parity, start)   # restored on return

    for e0 in D:
        for start in e0:
            other = e0[0] if e0[1] == start else e0[1]
            # the opening edge is *not* pre-used: it only counts once the walk closes
            walk([start, other], {e0}, other, -col[e0], start)
    # group decompositions: here D is small, so just count distinct single-trail walks
    return D, found


def main(argv):
    c = C5
    n = 5
    out = {"matrix": C5, "T": list(T5), "Tstar": list(TS5)}
    # metric
    viol = []
    for a, b, d in itertools.permutations(range(n), 3):
        if c[a][b] > c[a][d] + c[d][b]:
            viol.append((a, b, d))
    out["triangle_violations"] = len(viol)
    out["c(T)"] = cost(c, T5)
    out["c(Tstar)"] = cost(c, TS5)
    opts = [(t, cost(c, t)) for t in tours(n)]
    best = min(v for _, v in opts)
    out["optimal_cost"] = best
    out["optimal_tours"] = [list(t) for t, v in opts if v == best]
    out["all_costs"] = {str(t): v for t, v in opts}
    out["N2"] = {str(t): cost(c, t) for t in tours(n) if kdist(T5, t) == 2}
    D, walks = alt_decompositions(T5, TS5, n)
    parent = {v: v for v in range(n)}

    def find(x):
        while parent[x] != x:
            x = parent[x]
        return x
    for a, b in D:
        parent[find(a)] = find(b)
    comps = {}
    for v in range(n):
        comps.setdefault(find(v), []).append(v)
    out["components_of_D"] = [sorted(v) for v in comps.values()]
    out["D"] = [list(e) for e in D]
    out["deg_D"] = {v: degrees(map(tuple, D)).get(v, 0) for v in range(n)}
    out["D_is_simple_cycle"] = is_simple_cycle([tuple(e) for e in D])
    out["single_trail_walks"] = [list(w) for w in sorted(walks)]
    ET = edges(T5)
    out["gains_of_single_trail_walks"] = {
        str(list(w)): sum(c[w[i]][w[(i + 1) % len(w)]] *
                          (1 if frozenset((w[i], w[(i + 1) % len(w)])) in ET else -1)
                          for i in range(len(w)))
        for w in sorted(walks)}
    out["Ncyc_equals_N2_at_5"] = is_simple_cycle([tuple(e) for e in D]) is False and all(
        is_simple_cycle([tuple(sorted(e)) for e in (ET ^ edges(t))]) == (kdist(T5, t) == 2)
        for t in tours(n) if t != T5)
    p = os.path.join(HERE, "repro_ext1.json")
    with open(p, "w") as f:
        json.dump(out, f, indent=1)
    print(json.dumps({k: v for k, v in out.items() if k not in ("all_costs", "N2")}, indent=1))
    print("written", p)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
