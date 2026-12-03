"""Route QV independent self-test of the exact engine (`core.py`).

The check is INDEPENDENT of the engine's own construction: neighbours are
enumerated from scratch by cut positions on the directed cycle, permutation of
the three paths, and direction bits, compared as undirected edge sets.  Any
disagreement is a failure (no "same-belief" test).

Usage:  .venv/bin/python tsp/routes/r4_qv/src/selftest.py [n]
"""
import itertools
import random
import sys

sys.path.insert(0, __file__.rsplit("/", 1)[0])

import core as C


def undirected_edges(seq):
    n = len(seq)
    return frozenset((min(seq[i], seq[(i + 1) % n]), max(seq[i], seq[(i + 1) % n]))
                     for i in range(n))


def indep_neighbours(t):
    """k-opt neighbours of the undirected cycle t, recomputed from scratch."""
    n = len(t)
    out = set()
    for cuts in itertools.combinations(range(1, n), 3):
        c1, c2, c3 = cuts
        paths = [t[c3:] + t[:c1], t[c1:c2], t[c2:c3]]
        for perm in itertools.permutations(range(3)):
            for dirs in itertools.product([0, 1], repeat=3):
                seq = []
                for pi in perm:
                    seg = paths[pi] if dirs[pi] == 0 else paths[pi][::-1]
                    seq.extend(seg)
                if len(set(seq)) != n:
                    continue            # repeats a vertex -> not a reconnection
                out.add(undirected_edges(seq))
    return out


def run(n):
    tours = C.all_tours(n)
    # a deterministic integer-ish metric: squared-free but irrational -> use
    # float coordinates of a fixed pseudo-random instance
    rng = random.Random(12345)
    xy = [(rng.random(), rng.random()) for _ in range(n)]
    D = [[((xy[i][0] - xy[j][0]) ** 2 + (xy[i][1] - xy[j][1]) ** 2) ** 0.5
          for j in range(n)] for i in range(n)]
    codes = [C.tour_code(t, n) for t in tours]
    L = C.build_landscape(tours, codes, D)
    ok = True
    sample = rng.sample(range(len(tours)), min(40, len(tours)))
    for i in sample:
        ref = indep_neighbours(list(tours[i]))
        got = {undirected_edges(list(tours[j])) for j in L['nb'][i]}
        if got != ref:
            ok = False
            print(f"NEIGHBOUR MISMATCH n={n} tour={tours[i]} "
                  f"missing={len(ref - got)} extra={len(got - ref)}")
    for i in range(len(tours)):
        j = L['target'][i]
        if j != i and not (L['cost'][j] < L['cost'][i] - C.TIE_EPS):
            ok = False
            print(f"NON-IMPROVING STEP n={n} tour={tours[i]}")
        r = L['root'][i]
        if L['target'][r] != r:
            ok = False
            print(f"ROOT NOT FIXED n={n} tour={tours[i]}")
        if abs((L['cost'][i] - L['cstar'][i]) - (L['cost'][i] - L['cost'][r])) > 1e-12:
            ok = False
            print(f"CSTAR MISMATCH n={n} tour={tours[i]}")
    nattr = len({r for r in L['root']})
    print(f"n={n} tours={len(tours)} attractors={nattr} "
          f"roots_optimal={sum(1 for r in set(L['root']) if abs(L['cost'][r] - min(L['cost'])) < 1e-9)}")
    return ok


if __name__ == "__main__":
    ns = [int(x) for x in sys.argv[1:]] or [6, 7]
    allok = all([run(n) for n in ns])
    print("SELFTEST", "PASS" if allok else "FAIL")
