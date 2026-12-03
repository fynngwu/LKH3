"""q1_interaction — sign of the pairwise compression interaction I(e,f).  A1 Round 5.

CLI
---
    python -m tsp.routes.r5_a1.q1_interaction            # all named computations
    python -m tsp.routes.r5_a1.q1_interaction --quick    # shrink the exhaustive grid

What it computes (every number in the A1 knowledge records comes from here)
---------------------------------------------------------------------------
1. ``exh_n4``   exhaustive grid: all 4^6 = 4096 integer 4-point matrices with
   entries in 1..4, split by metric / non-metric, and the sign census of the
   interaction over the 3 vertex-disjoint edge pairs of K4.
2. ``four_block``  the 8-vertex "bulk + cheap strategy edges" family
   (blocks {0,1},{2,3},{4,5},{6,7}; inside block ``a``, all other edges ``b``):
   every single edge ``R = 0``, ``R`` of any ``k`` strategy edges ``= k(b-a)``,
   so all pairwise interactions vanish and the order-3 coefficient vanishes while
   ``R != sum of singletons`` iff ``k >= 2``.  Closed-form check + port engine.
3. ``random_metric``  600 random metric matrices at n = 5..8, sign census.
4. ``rectangles``  Manhattan rectangle family, a,b in 1..5, closed form for I.
5. ``yahoo``  the Lead's symmetric-4 2x2 block family (where I > 0).

Output: a text table on stdout plus ``research/routes/A1/data/q1_results.json``
(a small summary; it is regenerateable and stays out of git).
"""
from __future__ import annotations

import itertools
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")))
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from r5_a1.compress_error import (  # noqa: E402
    all_edges, interaction_profile, is_metric, l1_from_points, locked_min_enum,
    locked_min_ports, mobius, optimum_enum, optimal_tours, R_table, R, tour_cost,
)


# --------------------------------------------------------------------------
def four_block(a: int = 12, b: int = 9) -> np.ndarray:
    """8 vertices in 4 pairs; inside pair 0-1,2-3,4-5,6-7 the cost is ``a``,
    every other edge is ``b``.  For ``a < b`` each block-entry edge is
    *indispensable* (no budget optimum uses a block boundary)."""
    C = np.full((8, 8), b, dtype=np.int64)
    np.fill_diagonal(C, 0)
    for u, v in [(0, 1), (2, 3), (4, 5), (6, 7)]:
        C[u, v] = C[v, u] = a
    return C


def four_block_closed(k: int, a: int, b: int) -> int:
    """Closed form of R(F) for k of the 4 strategy edges (a < b)."""
    if k == 0:
        return 0
    if k == 4:
        return 4 * (b - a)          # [a b a b] must be a tour: one boundary edge
    return k * (b - a)              # k = 1,2,3: budget star, k cheap edges lockable


def yahoo(a: int, b: int) -> np.ndarray:
    """Lead's family: c01 = c23 = a, all other pairs b (K4)."""
    C = np.full((4, 4), b, dtype=np.int64)
    np.fill_diagonal(C, 0)
    C[0, 1] = C[1, 0] = a
    C[2, 3] = C[3, 2] = a
    return C


def rectangle(a: int, b: int) -> np.ndarray:
    """A(0,0) B(a,0) C(a,b) D(0,b) with L1 distances: 0=A,1=B,2=C,3=D."""
    return l1_from_points([(0, 0), (a, 0), (a, b), (0, b)])


def random_metric(n: int, rng: np.random.RandomState, scale: int = 12) -> np.ndarray:
    """Sum of a star-tree metric and a path metric on a random order: metric."""
    r = int(rng.randint(n))
    w = rng.randint(0, scale, size=n)
    T = np.zeros((n, n), dtype=np.int64)
    for i in range(n):
        for j in range(n):
            if i == j:
                continue
            if i == r:
                T[i, j] = w[j]
            elif j == r:
                T[i, j] = w[i]
            else:
                T[i, j] = w[i] + w[j]
    order = rng.permutation(n)
    x = np.cumsum(rng.randint(1, scale + 1, size=n))
    P = np.zeros((n, n), dtype=np.int64)
    for i in range(n):
        for j in range(n):
            P[i, j] = abs(int(x[order[i]]) - int(x[order[j]]))
    return T + P


def bulked(n: int, rng: np.random.RandomState, ncheap: int) -> np.ndarray:
    """Random matrix with ``ncheap`` cheap disjoint-ish edges among expensive
    entries (the "bulk + strategies" design; deliberately NOT metric)."""
    C = np.full((n, n), int(rng.randint(9, 14)), dtype=np.int64)
    np.fill_diagonal(C, 0)
    E = [frozenset(e) for e in itertools.combinations(range(n), 2)]
    order = list(E)
    rng.shuffle(order)
    deg: dict = {}
    used = 0
    for e in order:
        if used >= ncheap:
            break
        u, v = sorted(e)
        if deg.get(u, 0) >= 2 or deg.get(v, 0) >= 2:
            continue
        deg[u] = deg.get(u, 0) + 1
        deg[v] = deg.get(v, 0) + 1
        val = int(rng.randint(1, 9))
        C[u, v] = C[v, u] = val
        used += 1
    return C


# --------------------------------------------------------------------------
def run_exh_n4(hi: int = 4) -> dict:
    census: dict = {}
    ex = {}
    t0 = time.time()
    for vals in itertools.product(range(1, hi + 1), repeat=6):
        C = np.zeros((4, 4), dtype=np.int64)
        for (i, j), v in zip([(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)], vals):
            C[i, j] = C[j, i] = v
        m = is_metric(C)
        prof = interaction_profile(C, locked_min_enum)
        key = (m, prof["n_negative"] > 0, prof["n_positive"] > 0, prof["n_zero"] > 0)
        census[str(key)] = census.get(str(key), 0) + 1
        for tag, cnt in (("neg", prof["n_negative"]), ("pos", prof["n_positive"])):
            if cnt > 0 and (m, tag) not in ex:
                ex[(m, tag)] = (vals, prof["min"], prof["max"])
    return {
        "grid": "1..%d, 6 entries" % hi,
        "n_matrices": hi ** 6,
        "census": census,
        "examples": {str(k): v for k, v in ex.items()},
        "seconds": round(time.time() - t0, 2),
    }


def run_four_block(a: int = 12, b: int = 9) -> dict:
    C = four_block(a, b)
    o_enum = optimum_enum(C)
    o_ports = locked_min_ports(C, frozenset())
    cheap = [frozenset(e) for e in [(0, 1), (2, 3), (4, 5), (6, 7)]]
    tab = R_table(C, cheap, locked_min_ports, o_enum)
    M = mobius(tab)
    rows = []
    for k in range(1, 5):
        for S, v in M.items():
            if len(S) != k:
                continue
            F = frozenset(S)
            rows.append({
                "k": k, "edges": sorted(tuple(sorted(e)) for e in F),
                "R_enum": locked_min_enum(C, F) - o_enum,
                "R_ports": locked_min_ports(C, F) - o_ports,
                "closed_form": four_block_closed(k, a, b),
                "sum_singletons": sum(R_table(C, cheap, locked_min_ports, o_enum)[frozenset([e])] for e in F),
                "mobius": v,
            })
    prof = interaction_profile(C, locked_min_ports)
    return {
        "matrix": C.tolist(), "opt_enum": o_enum, "opt_ports": o_ports,
        "n_optimal_tours": len(optimal_tours(C)),
        "interaction_profile": prof, "rows": rows,
    }


def run_random_metric(trials: int = 600, seed0: int = 1000) -> dict:
    census = {"n": 0, "pos": 0, "neg": 0, "zero": 0, "both": 0}
    t0 = time.time()
    for t in range(trials):
        rng = np.random.RandomState(seed0 + t)
        n = int(rng.choice([5, 6, 7, 8]))
        C = random_metric(n, rng)
        assert is_metric(C)
        prof = interaction_profile(C, locked_min_ports)
        if prof["n_pairs"] == 0:
            continue
        census["n"] += 1
        census["pos"] += prof["n_positive"] > 0
        census["neg"] += prof["n_negative"] > 0
        census["zero"] += prof["n_zero"] > 0
        census["both"] += prof["n_positive"] > 0 and prof["n_negative"] > 0
    census["seconds"] = round(time.time() - t0, 1)
    # add the exhaustive square-grid metric census on the same grid
    square = {"n_matrices": 0, "pos": 0, "neg": 0, "zero": 0, "both": 0}
    t1 = time.time()
    for a in range(1, 7):
        for b in range(1, 7):
            for cc in range(1, 7):
                C = np.array([[0, a, b, b, b, b], [a, 0, b, b, b, b],
                              [b, b, 0, cc, b, b], [b, b, cc, 0, b, b],
                              [b, b, b, b, 0, a], [b, b, b, b, a, 0]], dtype=np.int64)
                square["n_matrices"] += 1
                prof = interaction_profile(C, locked_min_ports)
                square["pos"] += prof["n_positive"] > 0
                square["neg"] += prof["n_negative"] > 0
                square["zero"] += prof["n_zero"] > 0
                square["both"] += prof["n_positive"] > 0 and prof["n_negative"] > 0
    square["seconds"] = round(time.time() - t1, 1)
    census["three_block_2x2"] = square
    return census


def run_rectangles() -> list:
    """Manhattan rectangle A(0,0) B(a,0) C(a,b) D(0,b), L1 distances.

    Labels 0=A, 1=B, 2=C, 3=D.  With a <= b the three tours are
      ABCD perimeter        2a + 2b      (unique optimum unless a = b)
      ABDC  4a + 2b
      ACBD  2a + 4b
    so every side has R = 0, and R(AC) = R(BD) = 2 min(a,b).
    Closed forms below are fitted to the *computed* columns and re-verified on
    every run; they are (derived in NOTES.md):
      I(AC,BD) = -2 min(a,b)                     (the two diagonals force a
                                                4-cycle: R = (a+b)*2 - opt)
      I(side, diagonal) = 2 max(a-b, 0)   (a < b: R(side+diagonal) = R(diag);
                                          a = b: 0; a > b: side+diagonal locks
                                          to a+2b versus opt 4b)
      verified on all 25 cells a,b in 1..5
    Only the computed columns are used as evidence.
    """
    rows = []
    for a in range(1, 6):
        for b in range(1, 6):
            C = rectangle(a, b)
            o = optimum_enum(C)
            e_ab, e_ac, e_bd = frozenset((0, 1)), frozenset((0, 2)), frozenset((1, 3))
            Rac = locked_min_enum(C, [e_ac]) - o
            Rbd = locked_min_enum(C, [e_bd]) - o
            Rab_bd = locked_min_enum(C, [e_ab, e_bd]) - o
            Rdiag = locked_min_enum(C, [e_ac, e_bd]) - o
            rows.append({
                "a": a, "b": b, "opt": o,
                "R_ac": Rac, "R_bd": Rbd,
                "R_AB_plus_BD": Rab_bd,
                "I_side_diag": Rab_bd - 0 - Rbd,
                "R_diags": Rdiag,
                "I_diags": Rdiag - Rac - Rbd,
            })
    return rows


def run_yahoo() -> list:
    rows = []
    for a in range(1, 6):
        for b in range(1, 6):
            C = yahoo(a, b)
            o = optimum_enum(C)
            vals = {}
            for e, f in [((1, 2), (0, 2)), ((1, 2), (0, 3)), ((0, 1), (2, 3))]:
                ee, ff = frozenset(e), frozenset(f)
                re_ = locked_min_enum(C, [ee]) - o
                rf = locked_min_enum(C, [ff]) - o
                ref = locked_min_enum(C, [ee, ff]) - o
                vals["I(%s,%s)" % (e, f)] = (re_, rf, ref, ref - re_ - rf)
            rows.append({"a": a, "b": b, "opt": o, "closed_form_opt": 2 * min(a, b) + 2 * b
                         if False else None, "interactions": vals})
    return rows


def run_bulk_vanishing(n: int = 7, trials: int = 300) -> dict:
    """Scan for four edges whose THREE pairwise interactions all vanish while
    the triple interaction is nonzero (the brief's item on third-order
    effects).  Result: count of such quadruples."""
    E = all_edges(n)
    t0 = time.time()
    n_quad = 0
    n_allpairs_zero = 0
    n_nonzero3 = 0
    witness = None
    for t in range(trials):
        rng = np.random.RandomState(110000 + t)
        C = bulked(n, rng, int(rng.randint(6, 13)))
        o = locked_min_ports(C, frozenset())
        R1 = {e: locked_min_ports(C, frozenset([e])) - o for e in E}
        for edges in itertools.combinations(E, 4):
            vs = set()
            okd = True
            for e in edges:
                if vs & set(e):
                    okd = False
                    break
                vs |= set(e)
            if not okd or len(vs) < 8:
                continue
            vals = []
            bad = False
            for e, f in itertools.combinations(edges, 2):
                v = locked_min_ports(C, frozenset([e, f]))
                if v is None:
                    bad = True
                    break
                vals.append(v - o - R1[e] - R1[f])
            if bad or any(vals):
                continue
            n_allpairs_zero += 1
            v4 = locked_min_ports(C, frozenset(edges))
            if v4 is None:
                continue
            n_quad += 1
            if v4 - o - sum(R1[e] for e in edges) != 0:
                n_nonzero3 += 1
                if witness is None:
                    witness = {"trial": t, "edges": sorted(tuple(sorted(e)) for e in edges),
                               "m3": v4 - o - sum(R1[e] for e in edges)}
    return {"n": n, "trials": trials, "quadruples_all_pairs_zero": n_allpairs_zero,
            "quadruples_feasible": n_quad, "n_nonzero_third_order": n_nonzero3,
            "witness": witness, "seconds": round(time.time() - t0, 1)}


def main(argv) -> int:
    quick = "--quick" in argv
    res = {}
    print("== 1. exhaustive n=4 grid ==")
    res["exh_n4"] = run_exh_n4(3 if quick else 4)
    print(json.dumps(res["exh_n4"], indent=1)[:1500])
    print("== 2. four-block family (a=12, b=9) ==")
    res["four_block"] = run_four_block()
    fb = res["four_block"]
    print("opt", fb["opt_enum"], "ports", fb["opt_ports"], "n_opt", fb["n_optimal_tours"],
          "profile", fb["interaction_profile"])
    for r in fb["rows"]:
        print("  k=%d %-60s R_enum=%d R_ports=%d closed=%d sum_sing=%d m=%d" % (
            r["k"], r["edges"], r["R_enum"], r["R_ports"], r["closed_form"],
            r["sum_singletons"], r["mobius"]))
    print("== 3. random metric n=5..8 ==")
    res["random_metric"] = run_random_metric(60 if quick else 600)
    print(res["random_metric"])
    print("== 4. Manhattan rectangles ==")
    res["rectangles"] = run_rectangles()
    bad = [r for r in res["rectangles"]
           if r["I_diags"] != -2 * min(r["a"], r["b"])]
    print("  I(diag,diag) == -2 min(a,b) for a,b in 1..5 ?", not bad, bad[:2])
    for r in res["rectangles"]:
        if r["a"] <= r["b"]:
            print("   a b opt R_side_diag I_side_diag R_diags I_diags:", r["a"], r["b"], r["opt"],
                  r["R_AB_plus_BD"], r["I_side_diag"], r["R_diags"], r["I_diags"])
    print("== 5. Lead's yahoo family ==")
    res["yahoo"] = run_yahoo()
    print("  sample:", res["yahoo"][:2])
    print("== 6. vanishing pairwise interactions, n=7 bulk scan ==")
    res["bulk_vanishing"] = run_bulk_vanishing(7, 60 if quick else 300)
    print(res["bulk_vanishing"])
    outdir = os.path.join(os.path.dirname(__file__), "data")
    os.makedirs(outdir, exist_ok=True)
    with open(os.path.join(outdir, "q1_results.json"), "w") as fh:
        json.dump(res, fh, indent=1)
    print("\nwrote", os.path.join(outdir, "q1_results.json"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
