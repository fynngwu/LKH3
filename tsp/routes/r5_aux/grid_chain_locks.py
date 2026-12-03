"""Household testbed for compression SAFETY at large n (Round 5, Lead/AUX).

The grid-chain product of T-AUX-001 has 16r vertices, OPT = 16rs, and exactly
6^r optimal tours, one per choice of a Hamilton cycle in each 4x4 block.  Two
facts make it a large-n instrument for *lock safety* (never for R itself):

* a block's optimal structure is one of the 6 undirected Hamilton cycles of the
  4x4 grid graph, so "does a lock set annihilate every optimum" is a product of
  per-block counts:  N(F) = prod_i c_i(F_i),  c_i = #cycles containing F_i;
* therefore "the known optimum T is excluded" and "every optimum is excluded"
  are different events, and the gap between them is exactly computable at
  r = 10..100, which enumeration cannot reach.

Run: .venv/bin/python -m tsp.routes.r5_aux.grid_chain_locks
"""
from __future__ import annotations
import itertools
from collections import Counter
import numpy as np


def grid4_cycles():
    """All undirected Hamilton cycles of the 4x4 grid graph (expect 6)."""
    V = [(x, y) for x in range(4) for y in range(4)]
    idx = {v: i for i, v in enumerate(V)}
    adj = {i: [] for i in range(16)}
    for (x, y), i in idx.items():
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            j = idx.get((x + dx, y + dy))
            if j is not None:
                adj[i].append(j)
    cycles = set()
    start = 0
    def dfs(path, used):
        if len(path) == 16:
            if start in adj[path[-1]]:
                es = frozenset(frozenset((path[k], path[(k + 1) % 16])) for k in range(16))
                cycles.add(es)
            return
        for w in adj[path[-1]]:
            if w not in used:
                used.add(w); path.append(w)
                dfs(path, used)
                path.pop(); used.remove(w)
    dfs([start], {start})
    return V, adj, sorted(cycles, key=lambda s: sorted(map(sorted, s)))


def port_edges(V, adj):
    """Port edges: vertical edge at each border column joining lattice rows 2,3."""
    idx = {v: i for i, v in enumerate(V)}
    left = frozenset((idx[(0, 2)], idx[(0, 3)]))
    right = frozenset((idx[(3, 2)], idx[(3, 3)]))
    return left, right


def main():
    V, adj, cycles = grid4_cycles()
    print("number of 4x4 grid Hamilton cycles:", len(cycles), "(T-AUX-001 claims 6)")
    left, right = port_edges(V, adj)
    forced = sum(1 for c in cycles if left in c and right in c)
    print("cycles containing both port edges:", forced, "-> block choice count should be 6")

    # per-edge marginal frequency over the uniform block ensemble
    freq = Counter()
    for c in cycles:
        for e in c:
            freq[e] += 1
    print("distinct internal edges used:", len(freq), "of 24 grid edges")
    print("marginal freq distribution:", Counter(freq.values()))

    # joint compatibility of lock sets inside ONE block vs the independence guess
    edges = sorted(freq, key=lambda e: sorted(e))
    print("\nper-block lock-set compatibility c(F) (exact) vs independent guess n*prod(p):")
    n = len(cycles)
    for k in (1, 2, 3):
        worst = None
        over = None
        cnt = 0
        nz = 0
        for F in itertools.combinations(edges, k):
            c = sum(1 for cyc in cycles if frozenset(F) <= cyc)
            guess = n
            for e in F:
                guess *= freq[e] / n
            if worst is None or abs(c - guess) > abs(worst[0] - worst[1]):
                worst = (c, guess, F)
            # dangerous direction: independence says "survives" but nothing survives
            if c == 0 and guess > 0.5 and (over is None or guess > over[1]):
                over = (c, guess, F)
            nz += 1 if c == 0 else 0
            cnt += 1
        print("  k=%d  examined %5d sets  worst |c-guess|=%.3f (c=%d guess=%.3f)  "
              "sets with c=0: %d  dangerous (c=0 but guess>0.5): %s"
              % (k, cnt, abs(worst[0] - worst[1]), worst[0], worst[1], nz,
                 "none" if over is None else "c=0 guess=%.2f" % over[1]))

    # ---- large-r: backbone locking vs marginal-frequency locking -------------
    backbone = [e for e in edges if freq[e] == len(cycles)]
    common = [e for e in edges if freq[e] < len(cycles)]
    print("\nbackbone (in every block optimum): %d of %d internal edges = %.0f%%"
          % (len(backbone), len(edges), 100.0 * len(backbone) / len(edges)))
    print("other edges: freq distribution", Counter(freq[e] for e in common))

    def block_survival_counts(lock_edges):
        """c(F) = number of block cycles containing F (exact)."""
        return sum(1 for cyc in cycles if set(lock_edges) <= cyc)

    # exact: a random 4-subset of the eight freq-4 edges
    import itertools as _it
    tier2 = [e for e in common if freq[e] == 4]
    counts = [block_survival_counts(frozenset(backbone) | frozenset(c))
              for c in _it.combinations(tier2, 4)]
    n_lock = len(counts)
    frac_pos = sum(1 for c in counts if c > 0) / n_lock        # P(c > 0)
    mean_c = sum(counts) / n_lock                              # E[c]
    print("\n exact per-block lock census over all C(8,4) = %d four-subsets of the"
          " freq-4 tier:" % n_lock)
    print("   c(F) distribution:", Counter(counts))
    print("   P(at least one cycle survives) = %.4f   E[c] = %.4f   E[c]/6 = %.4f"
          % (frac_pos, mean_c, mean_c / 6))
    print("   backbone-only lock: c(F) = %d, P = 1 exactly"
          % block_survival_counts(frozenset(backbone)))

    print("\n P(at least one optimum survives), EXACT and closed form:")
    print("   r   backbone-only          backbone + 4 random freq-4 edges")
    for r in (1, 2, 3, 5, 10, 20, 40):
        print("  %3d        1.000                %.6f   ( = %.4f^%d )"
              % (r, frac_pos ** r, frac_pos, r))
    print("   note: E[# surviving optima] = (E[c]/6)^r * 6^r per block product ->"
          " the *expected count* decays as %.4f^r, much faster than the survival"
          " probability %.4f^r" % (mean_c / 6, frac_pos))

    print("""
Interpretation (exact, not statistical): the number of surviving optima is
N(F) = prod_i c_i(F_i) with c_i = #{block cycles containing F_i}.  Backbone
edges (in all 6 block cycles) have c_i = 6, so locking them costs nothing and
keeps 6^r optima alive.  A lock set that also takes four of the eight freq-4
edges has c_i = 0 with probability 14/70, so an optimum survives with
probability exactly (4/5)^r, and the expected NUMBER of survivors decays as
(E[c]/6)^r = 0.148^r.  Marginal frequency cannot tell "c_i = 6" from "c_i > 0
with probability 0.8"; at scale that is the difference between a safe lock and
a fatal one, and it is a property of the *joint* event only.""")

    return 0


if __name__ == "__main__":
    main()
