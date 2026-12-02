#!/usr/bin/env python3
"""M-A: exact enumeration of the alternating structure of D = T△T'.

This script is the executable version of the two corrected statements of D-MA-001:

  (#TS)  the number of TRANSITION SYSTEMS (opposite-colour pairings of the D-edges at
         every degree-4 vertex) is exactly 2^{z(D)};
  (#PART) the number of support partitions (collections of edge-sets of
          alternating closed trails, ignoring cyclic order) is <= 2**z.

By contrast altcycle.decompositions preserves cyclic order up to rotation and
reversal; these are different objects, not a direction-deduplication bug.
At z=1 X-MA-001 has two distinct cyclic trails with the same edge support,
whereas the K7 example in selftest has two different support partitions.

Run:
  taskset -c 8 .venv/bin/python tsp/routes/ma_graph/altstruct.py --selftest
  taskset -c 8 .venv/bin/python tsp/routes/ma_graph/altstruct.py --table 7
"""
from __future__ import annotations

import itertools
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from altcycle import all_tours, decompositions, edge_list, n_components, symdiff_coloured, z_of  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))


def incidences(D):
    at = {}
    for i, (a, b) in enumerate(D):
        at.setdefault(a, []).append(i)
        at.setdefault(b, []).append(i)
    return at


def vertex_pairings(inc, colour):
    """pairings of the incident D-edges: a list of lists of (e, f) opposite-colour pairs"""
    if len(inc) == 0 or len(inc) == 2 and colour[inc[0]] != colour[inc[1]]:
        return [[(inc[0], inc[1])]] if len(inc) == 2 else [[]]
    if len(inc) == 2:
        return []                      # two D-edges of the same colour: impossible
    if len(inc) != 4:
        return []
    t = [e for e in inc if colour[e] > 0]
    tp = [e for e in inc if colour[e] < 0]
    if len(t) != 2 or len(tp) != 2:
        return []
    return [[(t[0], tp[0]), (t[1], tp[1])], [(t[0], tp[1]), (t[1], tp[0])]]


def walk_transition_system(D, pair):
    """walk every trail out of the pairing `pair[(edge_id, vertex)] -> edge_id`.
    Returns the decomposition as a sorted tuple of sorted edge-id tuples, or None."""
    n = len(D)
    used, trails = set(), []
    for e0 in range(n):
        if e0 in used:
            continue
        a, b = D[e0]
        trail, e, v = [e0], e0, b
        used.add(e0)
        while True:
            f = pair.get((e, v))
            if f is None:
                return None
            if f == e0 and v == a:
                break
            if f in used:
                return None
            used.add(f)
            trail.append(f)
            x, y = D[f]
            v = y if x == v else x
            e = f
        trails.append(tuple(sorted(trail)))
    if len(used) != n:
        return None
    return tuple(sorted(trails))


def enumerate_structure(D, colour):
    """(#transition systems, sorted list of distinct edge-support partitions)."""
    at = incidences(D)
    verts = sorted(at)
    per = [vertex_pairings(at[v], colour) for v in verts]
    if any(not p for p in per):
        return 0, []
    systems, decs = 0, set()
    for combo in itertools.product(*per):
        pair = {}
        for v, pairing in zip(verts, combo):
            for (e, f) in pairing:
                pair[(e, v)] = f
                pair[(f, v)] = e
        dec = walk_transition_system(D, pair)
        if dec is None:
            continue
        systems += 1
        decs.add(dec)
    return systems, sorted(decs)


def table(nmax):
    """for n = 4..nmax: z(D) -> the set of (#TS, #decompositions) observed over ALL pairs"""
    out = {}
    examples = {}
    for n in range(4, nmax + 1):
        T = tuple(range(n))
        for t in all_tours(n):
            if t == T:
                continue
            D, colour = symdiff_coloured(T, t)
            z = z_of(D)
            ts, decs = enumerate_structure(D, colour)
            out.setdefault(z, set()).add((ts, len(decs)))
            if len(decs) > 1 and z not in examples:
                examples[z] = (tuple(T), t, decs)
    return out, examples


def selftest():
    ok = True

    def chk(name, cond):
        nonlocal ok
        if not cond:
            print("FAIL:", name)
            ok = False

    # X-MA-001: z(D) = 1
    D, colour = symdiff_coloured((0, 1, 2, 3, 4), (0, 1, 3, 4, 2))
    chk("X-MA-001 |D| = 6", len(D) == 6)
    chk("X-MA-001 z(D) = 1", z_of(D) == 1)
    ts, decs = enumerate_structure(D, colour)
    chk("X-MA-001 #TS = 2", ts == 2)
    chk("X-MA-001 #DEC = 1 (NOT 2)", len(decs) == 1)
    chk("X-MA-001 single trail", len(decs[0]) == 1)
    # the n = 6 witness with two decompositions
    D6, c6 = symdiff_coloured((0, 1, 2, 3, 4, 5), (0, 1, 3, 5, 4, 2))
    chk("n=6 witness z = 2", z_of(D6) == 2)
    ts6, decs6 = enumerate_structure(D6, c6)
    chk("n=6 witness #TS = 4", ts6 == 4)
    chk("n=6 witness #DEC = 2", len(decs6) == 2)
    shapes = sorted(len(d) for d in decs6)
    chk("n=6 witness: one 8-trail and one (4,4)", shapes == [1, 2])
    d7, c7 = symdiff_coloured(tuple(range(7)), (0, 1, 3, 2, 4, 6, 5))
    ts7, parts7 = enumerate_structure(d7, c7)
    chk("K7 z=1 can have two support partitions", z_of(d7) == 1 and ts7 == 2 and parts7 == [
        ((0, 1, 2, 3, 4, 5, 6, 7),), ((0, 1, 6, 7), (2, 3, 4, 5)),
    ])
    for n in (4, 5, 6, 7):
        T = tuple(range(n))
        for t in all_tours(n)[1:]:
            DD, cc = symdiff_coloured(T, t)
            ts_, parts = enumerate_structure(DD, cc)
            _, walks = decompositions(T, t)
            index = {e: i for i, e in enumerate(DD)}
            from_walks = {tuple(sorted(tuple(index[e] for e in edge_list(w)) for w in p)) for p in walks}
            chk(f"systems/ordered walks n={n} {t}", ts_ == len(set(walks)) == 2 ** z_of(DD))
            chk(f"support partitions n={n} {t}", from_walks == set(parts))
            chk(f"trail connectivity n={n} {t}", any(len(p) == 1 for p in parts) == (n_components(DD) == 1))
    print("altstruct selftest:", "OK" if ok else "FAILURES")
    return 0 if ok else 1


def main(argv):
    if "--selftest" in argv:
        return selftest()
    if "--table" in argv:
        n = int(argv[argv.index("--table") + 1])
        out, ex = table(n)
        print(f"{'z':>2} {'2^z':>5} observed (#transition systems, #decompositions)")
        for z in sorted(out):
            print(f"{z:>2} {2 ** z:>5} {sorted(out[z])}")
        e = {str(k): {"T": list(v[0]), "T_star": list(v[1]),
                      "decompositions": [[list(x) for x in d] for d in v[2]]}
             for k, v in ex.items()}
        print("first example with >1 decomposition at each z:", e)
        with open(os.path.join(HERE, "altstruct.json"), "w") as f:
            json.dump({"nmax": n, "table": {str(z): sorted(out[z]) for z in sorted(out)},
                       "examples": e}, f, indent=1)
        return 0
    print(__doc__)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
