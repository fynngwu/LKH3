"""Block 1 verification of the structural claims in tsp/mathtools/coarsen.py.

Docstring claim A (module header, lines 25-36):
  "A tour visits S contiguously iff it contains some spanning path of S as edge
   set: interior vertices of that path already have degree 2, so they admit no
   external edge."
Docstring claim B:
  "the compressed space {tours visiting each block of a partition contiguously}
   is a union of edge-locked spaces Omega(P_1 u ... u P_k) over direction
   choices, and the coarse optimisation is a TSP with two ports per supernode."
Docstring claim C: "Restoration is the identity on tours: there is NO
   decompression error, only the compression error R of the locked paths."
Claim D: "solved exactly in O(2^k k^2) by solve_ports."

Auditor tests:
  A  -- prove/disprove the iff (found true, with the |S|=1 vacuity caveat).
  B  -- enumerate the compressed space and compare it with
        union over direction choices of edge-locked spaces.  Key question: is
        every contiguous tour expressible as "spanning path of block b in a
        FIXED direction" (coarsen's model) or does the block path have to be
        re-optimised?  Also: does a contiguous tour's block path have to be the
        MINIMUM path?  coarsen's solve_ports uses inner = block_internal_cost in
        the block's GIVEN order and never reoptimises it, so a contiguous tour
        whose block path is not the given order is OUTSIDE the coarse space.
        That is the real compression error, and it is NOT "R of locked paths".
  C  -- check whether coarse_optimum_bruteforce restricts restoration: it only
        enumerates block orders x block directions of the given internal order.
        Is a tour outside that set ever optimal?  Yes -- exhibit it.
"""
import itertools
import json
import sys

import numpy as np

sys.path.insert(0, "/home/wufy/projects/LKH3")
sys.path.insert(0, "/home/wufy/projects/LKH3/tsp/routes/r5_a10")
from core import all_tours, vertex_seq_from_tour  # noqa: E402


def contiguous(t, B):
    B = set(B)
    inside = [e for e in t if e <= B]
    crossing = [e for e in t if (e & B) and not e <= B]
    return len(crossing) == 2 and len(inside) == len(B) - 1


def contains_spanning_path(t, B):
    B = set(B)
    inside = [e for e in t if e <= B]
    if len(inside) != len(B) - 1:
        return False
    deg = {}
    for e in inside:
        for v in e:
            deg[v] = deg.get(v, 0) + 1
    return set(deg) == B and max(deg.values()) <= 2 and sum(1 for d in deg.values() if d == 1) == 2


def show(C, blocks, tag=""):
    n = len(C)
    w = {frozenset(e): int(C[e[0], e[1]]) for e in itertools.combinations(range(n), 2)}
    best = min(sum(w[e] for e in t) for t in all_tours(n))
    opt_tours = [t for t in all_tours(n) if sum(w[e] for e in t) == best]
    # coarse space: block orders x directions, blocks in their given order
    coarse = set()
    for order in itertools.permutations(range(len(blocks))):
        for dirs in itertools.product((0, 1), repeat=len(blocks)):
            seq = []
            for b in order:
                blk = list(blocks[b])
                seq.extend(blk if dirs[b] == 0 else blk[::-1])
            coarse.add(frozenset(frozenset((seq[i], seq[(i + 1) % n])) for i in range(n)))
    contig = [t for t in all_tours(n) if all(contiguous(t, B) for B in blocks)]
    return {"cost": best, "n_opt": len(opt_tours),
            "opt_tours": [vertex_seq_from_tour(t) for t in opt_tours],
            "coarse_space_size": len(coarse),
            "contiguous_space_size": len(contig),
            "coarse_equals_contiguous": set(contig) == coarse,
            "contig_configs": [vertex_seq_from_tour(t) for t in contig],
            "coarse_configs": sorted(
                [tuple(seq) for order in itertools.permutations(range(len(blocks)))
                 for dirs in itertools.product((0, 1), repeat=len(blocks))
                 for seq in [[v for b in order for v in (list(blocks[b]) if dirs[b] == 0 else list(blocks[b])[::-1])]]])}


if __name__ == "__main__":
    out = {}
    # ---------------------------------------------------------------- claim A
    bad = 0
    for n in (4, 5, 6):
        w = {frozenset(e): (hash(tuple(sorted(e))) % 5) + 1 for e in itertools.combinations(range(n), 2)}
        for t in all_tours(n):
            for k in range(2, n - 1):
                for B in itertools.combinations(range(n), k):
                    if contiguous(t, frozenset(B)) != contains_spanning_path(t, frozenset(B)):
                        bad += 1
    out["claim_A_iff_violations"] = bad

    # ---------------------------------------------------------------- claim A2
    # |S| = 1: every tour "contains the trivial spanning path" of one vertex
    # but vertex 0 is contiguous in every tour (trivially). So the iff holds
    # vacuously. Report it.
    out["claim_A_singleton_note"] = ("for |S|=1 both sides are true trivially; "
                                     "the lemma's degree-2 argument is vacuous there")

    # ---------------------------------------------------------------- claim B/C
    # Find an instance where the optimum is contiguous yet OUTSIDE the coarse
    # space (block internal order not re-optimised, or non-adjacent blocks).
    rng = np.random.RandomState(3)
    found = []
    for trial in range(4000):
        n = 6
        pts = rng.randint(0, 14, size=(n, 2))
        C = np.zeros((n, n), dtype=np.int64)
        for i in range(n):
            for j in range(n):
                C[i, j] = abs(pts[i, 0] - pts[j, 0]) + abs(pts[i, 1] - pts[j, 1])
        blocks = [[0, 1, 2], [3, 4, 5]]
        r = show(C, blocks)
        if not r["coarse_equals_contiguous"]:
            found.append({"trial": trial, "blocks": blocks, "C": C.tolist(),
                          "opt_cost": r["cost"], "opt_tours": r["opt_tours"],
                          "coarse_space": r["coarse_space_size"],
                          "contiguous_space": r["contiguous_space_size"],
                          "contig_configs": r["contig_configs"],
                          "coarse_configs": r["coarse_configs"]})
            if len(found) >= 3:
                break
    out["claim_B_mismatch_examples"] = found
    print(json.dumps(out, indent=1, default=str))
