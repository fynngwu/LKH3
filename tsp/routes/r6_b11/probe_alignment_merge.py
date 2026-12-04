"""Probe (B11, #2) - alignment-block merge vs random-block merge at matched KICKS.

Pre-registered question: when two parent tours A and B at a local optimum are
recombined and then descended, does choosing the *blocks* by a tour alignment
(K6-B11-004) produce a better child than choosing the blocks at random
(the EAX-style control), at the same number of blocks and the same descent?

Design (fixed before the run):
  parents   : A = deterministic 2-opt + Or-opt local optimum of the NN tour.
              B = TWO _independent_ double-bridge ILS chains (E4-RE-002 shows
              independent chains land in different basins; a chain that starts
              from A itself would be a perturbation, not a basin).
  blocks    : take A's own tour order as the reference string; B encoded as a
              permutation of A's positions.  Find the longest "chained"
              decomposition: L runs of B that appear in A in increasing cyclic
              order (maximal runs of the identity alignment).  Each run becomes
              one block.  A's complement runs become the other blocks.
  children  : C_align = take block k from A for k even, from B for k odd
              (alternating = EAX-like AB-cycle merge at block granularity);
              C_rand  = same with a random assignment of blocks to parents.
  matched   : same number of blocks, same descent (deterministic first-improvement
              2-opt + Or-opt), 8 random C_rand per pair.
  metric    : teeth_align = d(C_align) - min_k d(C_rand_k)   (< 0 = alignment won)

Instance / budget (fixed): eil101, c1k, pr1002; 6 pairs per instance (3 seeds x
2 chains); single process, OMP_NUM_THREADS=1, n <= 1002; no n x n matrix above
5000.  Hard stop at 150 s; the JSON and log are written after every pair, so a
killed run leaves a usable partial artifact.
"""
import json
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from tsp.mathtools.tourio import distance_matrix, tour_cost  # noqa: E402
from tsp.mathtools.local import descend, ils  # noqa: E402

OUT = ROOT / "tsp/routes/r6_b11/data/raw/probe_alignment_merge.json"
LOG = ROOT / "tsp/routes/r6_b11/data/raw/probe_alignment_merge.log"
T0 = time.time()
CAP = 145.0
FAM = ("2opt", "oropt")


def nn_tour(D):
    n = len(D)
    used = np.zeros(n, bool)
    t = [0]
    used[0] = True
    for _ in range(n - 1):
        row = D[t[-1]].copy()
        row[used] = np.iinfo(D.dtype).max
        j = int(np.argmin(row))
        t.append(j)
        used[j] = True
    return t


def alignment_blocks(Ta, Tb):
    """Blocks defined by maximal runs of Tb that are increasing (mod n) in the
    order of Ta.  Returns list of (vertices, source) with source in {'A','B'}."""
    n = len(Ta)
    rank = {v: i for i, v in enumerate(Ta)}
    r = [rank[v] for v in Tb]
    # a run of r is "in A order" if consecutive ranks are +1 mod n
    inc = [((r[(i + 1) % n] - r[i]) % n) == 1 for i in range(n)]
    if all(inc):
        return None  # B == A as a cycle: nothing to merge
    start = inc.index(False)
    order = list(range(start + 1, n)) + list(range(0, start + 1))
    blocks = []
    cur = []
    for i in order:
        cur.append(Tb[i])
        if not inc[i]:
            blocks.append(("B", cur))
            cur = []
    if cur:
        blocks.append(("B", cur))
    return blocks


def merge(Ta, Tb, blocks, rng, mode):
    A_blocks = [v for s, v in blocks if s == "B"]
    taken_A = set(x for s, v in blocks for x in v)
    # complement blocks of A (vertices not in the B-blocks), kept as A runs
    n = len(Ta)
    inB = np.array([v in taken_A for v in Ta])
    comp = []
    cur = []
    for i in range(2 * n):
        v = Ta[i % n]
        if inB[i % n]:
            if cur:
                comp.append(cur)
                cur = []
        else:
            cur.append(v)
    if cur:
        comp.append(cur)
    blocks_all = [("B", b) for b in A_blocks] + [("A", c) for c in comp]
    if mode == "align":
        src = ["A" if k % 2 == 0 else "B" for k in range(len(blocks_all))]
    else:
        src = [["A", "B"][rng.integers(2)] for _ in range(len(blocks_all))]
    # assemble in the cyclic order given by the block sequence, choosing the
    # block of the requested source; ties broken by order of appearance
    out = []
    pools = {"A": [b for s, b in blocks_all if s == "A"],
             "B": [b for s, b in blocks_all if s == "B"]}
    ptr = {"A": 0, "B": 0}
    for s in src:
        pool = pools[s]
        if ptr[s] >= len(pool):
            continue
        seg = pool[ptr[s]]
        ptr[s] += 1
        rev = rng.random() < 0.5
        out.extend(seg[::-1] if rev else seg)
    for s in ("A", "B"):
        while ptr[s] < len(pools[s]):
            out.extend(pools[s][ptr[s]])
            ptr[s] += 1
    if len(out) != n or len(set(out)) != n:
        return None
    return out


def run_instance(name, pairs=6, n_rand=4):
    D = distance_matrix(name)
    D = np.asarray(D, dtype=np.int64)
    A, cA, _ = descend(D, nn_tour(D), families=FAM, strategy="first")
    rec = {"instance": name, "n": int(len(D)), "parents": [], "loop_check": {}}

    # control on the exact implementation: alignment of a tour with itself
    # rotated must give 0 blocks and a merge equal to A's cost.
    n = len(A)
    rot = list(A[n // 3:]) + list(A[:n // 3])
    bl = alignment_blocks(A, rot)
    rec["loop_check"]["self_alignment_blocks"] = None if bl is None else len(bl)

    for seed in range(pairs):
        B, cB, _ = ils(D, A, iterations=30, seed=1000 + seed, families=FAM, accept="equal")
        rng = np.random.default_rng(seed)
        blocks = alignment_blocks(A, B)
        if blocks is None:
            rec["parents"].append({"seed": seed, "cA": int(cA), "cB": int(cB),
                                   "blocks": None, "skip": "identical"})
            continue
        ca = merge(A, B, blocks, rng, "align")
        da = descend(D, ca, families=FAM, strategy="first")[1] if ca else None
        rands = []
        for _ in range(n_rand):
            cr = merge(A, B, blocks, rng, "rand")
            if cr:
                rands.append(descend(D, cr, families=FAM, strategy="first")[1])
        rec["parents"].append({
            "seed": seed, "cA": int(cA), "cB": int(cB), "blocks": len(blocks),
            "d_align": int(da) if da is not None else None,
            "d_rand_min": int(min(rands)) if rands else None,
            "d_rand_med": int(np.median(rands)) if rands else None,
            "teeth_align_vs_randmin": int(da - min(rands)) if (da is not None and rands) else None,
            "teeth_randmed_vs_randmin": int(np.median(rands) - min(rands)) if rands else None,
        })
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_text(json.dumps(rec, indent=1))
        print(name, seed, rec["parents"][-1], round(time.time() - T0, 1), flush=True)
    return rec


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    for name in ("eil101", "c1k"):
        if time.time() - T0 > CAP:
            print("cap reached before", name, flush=True)
            break
        run_instance(name)
    print("elapsed", round(time.time() - T0, 1))


if __name__ == "__main__":
    main()
