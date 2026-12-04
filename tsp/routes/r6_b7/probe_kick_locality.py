"""B7 probe (Round 6) -- how local is a double-bridge kick, and what state could
survive it?

DECIDES: the precondition of the incremental-search transfer (K6-B7-001).
If the region a kick can perturb is a small constant fraction of n, an
incremental repair of the search state (D*/LPA* style) has a chance to cost less
than a restart.  If it is ~n under every bookkeeping model tried, the transfer
needs a different invariant.

NOT an LKH run and NOT a timing comparison.

*** ORACLE-CEILING DIAGNOSTIC (audit AUD-V-6-001, option (b)). ***
Every descent starts from the PUBLISHED OPTIMAL tour.  Per
research/algorithm_eval_protocol.md A.3 a reference tour may be used to find
structure, but it must not be a solver input; here it is, deliberately, to
measure the *spread* of the kick+descent from the best possible start.  The
resulting numbers are an UPPER BOUND on the effects a real run sees (a real run
starts from a NN/random tour and is not 2-opt optimal), so they must NEVER be
quoted as a kick-quality measurement.  A neutral-start re-run (nearest neighbour
from node 0) is available: `--start nn`; see
tsp/routes/r6_b7/data/probe_kick_locality_nn.tsv.  All
descent uses a 10-nearest-neighbour 2-opt (as a candidate-limited local search
stands in LKH's candidate set).  The descent is short (kmax accepted moves) and
already local-optimal on TSPLIB optima, so the reference tour is NOT descended
away from: after any bounded number of 2-opt moves it is still a near-local
optimum and every candidate is still meaningful.

Per (instance, seed) the probe records
  kick_delta        increase in tour cost caused by the kick alone
  filtered_gain     LKH-style filtered gain of the kick (negative = worse)
  c_after, moves    descent result and #accepted 2-opt moves
  ipm               #nodes with an improving 2-opt move AFTER descent
  same_both         #nodes whose both tour edges are unchanged vs the reference
  diam              position-diameter of the new edges (insertion model)
  dirty_seg         grounded runs model: let SEG=--seg; after the kick the tour
                    is 4 old-contiguous chains; dirty = SEG per chain (both
                    boundaries) or chain length if shorter
  dirty_end         same model, measured on the post-descent tour: update every
                    dirty node, accept 2-opt moves on dirty nodes, re-run; the
                    upper bound on dirty nodes reachable from the kick is
                    dirty_end (grounded: all runs are old-contiguous code paths)
  ipm_in_dirty_end  #improving nodes that lie inside dirty_end  (this is the
                    number that decides: if it is ~= n, a cold pass is needed
                    regardless of bookkeeping)

Usage
  OMP_NUM_THREADS=1 .venv/bin/python tsp/routes/r6_b7/probe_kick_locality.py \
      --insts pr1002,fnl4461 --seeds 8 --kmax 30 --seg 300 \
      --out tsp/routes/r6_b7/data/probe_kick_locality.tsv
"""
import argparse
import os
import random
import sys
import time

import numpy as np

sys.path.insert(0, ".")
import tsp.mathtools.tourio as tourio  # noqa: E402


class Tour:
    def __init__(self, D, seq, near_k=10):
        self.D = D
        self.n = len(seq)
        self.near_k = near_k
        self.order = list(seq)                      # position -> node
        self.succ = [0] * self.n
        self.pos = [0] * self.n
        for i, v in enumerate(self.order):
            self.pos[v] = i
            self.succ[v] = self.order[(i + 1) % self.n]
        self._near = [None] * self.n

    def near_pos(self, a):
        """Positions p != pos(a) of the nearest nodes to a (cached per tour)."""
        if self._near[a] is None:
            row = self.D[a].astype(np.float64)
            kk = min(self.near_k + 3, self.n)
            idx = np.argpartition(row, kk - 1)[:kk]
            idx = sorted((int(i) for i in idx if i != a), key=lambda x: row[x])
            self._near[a] = [self.pos[i] for i in idx][: self.near_k]
        return self._near[a]

    def rebuild(self):
        """Recompute succ/pos from order after succ-level moves."""
        self.pos = [0] * self.n
        for i, v in enumerate(self.order):
            self.pos[v] = i
            self.succ[v] = self.order[(i + 1) % self.n]
        self._near = [None] * self.n

    def cost(self):
        D = self.D
        return int(sum(D[i, self.succ[i]] for i in range(self.n)))


def two_opt_gain(tour, a):
    """Best 2-opt move with first node a: replace (a,b),(c,d) by (a,c),(b,d)."""
    succ = tour.succ
    D = tour.D
    b = succ[a]
    row = D[a]
    best_g, best = 0, None
    for p in tour.near_pos(a):
        c = tour.order[p]
        if c == a or c == b:
            continue
        d = succ[c]
        if d == a or d == b:
            continue
        g = int(row[c]) + int(D[b, d]) - int(row[b]) - int(D[c, d])
        if g < best_g:
            best_g, best = g, (b, c, d)
    return best_g, best


def apply_2opt(tour, a, mv):
    b, c, d = mv
    succ = tour.succ
    x, prev = b, a
    while True:                      # reverse the path b..c
        nx = succ[x]
        succ[x] = prev
        prev = x
        if x == c:
            break
        x = nx
    succ[a] = c
    succ[b] = d


def kick(tour, rng):
    """LKH KSwapKick form: cut (p1-1,p1) (p2-1,p2) (p3-1,p3) (n-1,0),
    reconnect A C B D.  Reports the unfiltered and LKH-filtered gain."""
    n, order, D = tour.n, tour.order, tour.D
    p1, p2, p3 = sorted(rng.sample(range(1, n), 3))
    A, B, C, Dd = order[:p1], order[p1:p2], order[p2:p3], order[p3:]
    cut = [(order[p1 - 1], order[p1]), (order[p2 - 1], order[p2]),
           (order[p3 - 1], order[p3]), (order[n - 1], order[0])]
    join = [(order[p1 - 1], C[0]), (C[-1], B[0]), (B[-1], Dd[0]), (Dd[-1], order[0])]
    seq = A + C + B + Dd
    if sorted(seq) != list(range(n)):
        raise SystemExit("FATAL: kick did not preserve the tour")
    old = sum(int(D[u, v]) for u, v in cut)
    new = sum(int(D[u, v]) for u, v in join)
    filt = sum(1 for u, v in cut if tour.pos[v] in tour.near_pos(u))
    # FilteredGain (LKH.lc): for G < 0, -1 per cut edge that is a candidate of an
    # endpoint and +1 per join edge that is not; keep only the first term here.
    gain = old - new
    return Tour(D, seq, tour.near_k), gain, gain - filt, new - old


def descent(tour, kmax, dirty_pos=None):
    """2-opt closure.  Two campaign variants:
       unrestricted (dirty_pos None): visit positions in order, accept any move;
       restricted   (dirty_pos a set): only nodes at dirty positions are tested.
    Returns (moves, visits) where visits counts node tests."""
    moves = 0
    visits = 0
    order = tour.order
    i = 0
    if dirty_pos is not None:
        todo = sorted(dirty_pos)
        k = 0
        while k < len(todo) and moves < kmax and visits < 4 * tour.n:
            a = order[todo[k]]
            k += 1
            visits += 1
            _, mv = two_opt_gain(tour, a)
            if mv is None:
                continue
            apply_2opt(tour, a, mv)
            moves += 1
            tour.rebuild()
        return moves, visits
    while moves < kmax and i < 4 * tour.n:
        a = order[i % tour.n]
        i += 1
        visits += 1
        _, mv = two_opt_gain(tour, a)
        if mv is None:
            continue
        apply_2opt(tour, a, mv)
        moves += 1
        tour.rebuild()
    return moves, visits


def improving_nodes(tour, subset=None):
    nodes = tour.order if subset is None else subset
    cnt = 0
    for a in nodes:
        _, mv = two_opt_gain(tour, a)
        if mv is not None:
            cnt += 1
    return cnt


def runs_of(old_order, new_order):
    n = len(old_order)
    pos = {v: i for i, v in enumerate(old_order)}
    starts = [0]
    for i in range(1, n):
        u, v = new_order[i - 1], new_order[i]
        if (pos[v] - pos[u]) % n != 1:
            starts.append(i)
    starts.append(n)
    return [(starts[k], starts[k + 1]) for k in range(len(starts) - 1)]


def dirty_set(old_order, new_order, seg):
    dirty = set()
    for a, b in runs_of(old_order, new_order):
        if b - a < seg:
            dirty.update(range(a, b))
        else:
            dirty.update(range(a, a + seg))
            dirty.update(range(b - seg, b))
    return dirty


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--insts", default="pr1002,fnl4461")
    ap.add_argument("--seeds", type=int, default=8)
    ap.add_argument("--kmax", type=int, default=30)
    ap.add_argument("--seg", type=int, default=300)
    ap.add_argument("--start", choices=["oracle","nn"], default="oracle")
    ap.add_argument("--near", type=int, default=10)
    ap.add_argument("--out", default="tsp/routes/r6_b7/data/probe_kick_locality.tsv")
    a = ap.parse_args()
    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    cols = ("inst\tn\tseed\tstart\tkick_delta\trel_kick\tfiltered_gain\tc_after\tmoves\t"
            "ipm_before\tipm_after\tsame_both\tpct_same_both\tdiam\tpct_diam\t"
            "runs\tdirty\tpct_dirty\tdirty_end\tpct_dirty_end\tipm_in_dirty_end\t"
            "visits_free\tvisits_restricted\tmoves_restricted\tipm_after_restricted\n")
    with open(a.out, "w") as f:
        f.write(cols)
    t0 = time.time()
    for inst in [s.strip() for s in a.insts.split(",") if s.strip()]:
        D = tourio.distance_matrix(inst)
        ref = tourio.read_tour_file(tourio.find_reference_tour(inst))
        n = len(ref)
        if a.start == "nn":
            from probe_nn_start import nn_tour
            ref = nn_tour(D)
        c0 = sum(int(D[ref[i], ref[(i + 1) % n]]) for i in range(n))
        print(f"[{inst}] n={n} ref={c0}", flush=True)
        for seed in range(a.seeds):
            rng = random.Random(7919 * seed + 17 * len(inst))  # instance-specific stream
            base = Tour(D, ref, a.near)
            t, g, gf, delta = kick(base, rng)
            if t.cost() - c0 != delta:
                raise SystemExit(f"FATAL: kick delta {t.cost()-c0} != {delta}")
            ipm_before = improving_nodes(t)
            same_both = sum(1 for u in range(n)
                            if t.succ[u] == base.succ[u] and t.succ[t.succ[u]] == base.succ[base.succ[u]])
            nm = [(t.order[i], t.order[(i + 1) % n]) for i in range(n)]
            new_edges = [i for i, e in enumerate(nm) if (ref[i % n], ref[(i + 1) % n]) != e and
                         (e not in {(ref[j], ref[(j + 1) % n]) for j in range(0, n)})]
            diam = 0
            for i in new_edges:
                pu, pv = base.pos[nm[i][0]], base.pos[nm[i][1]]
                lo, hi = min(pu, pv), max(pu, pv)
                diam = max(diam, hi - lo + 1, n - (hi - lo + 1))
            runs = runs_of(ref, t.order)
            dirty = dirty_set(ref, t.order, a.seg)
            # campaign A: unrestricted (every node may be tested)
            tA = Tour(D, t.order, a.near)
            moves, visits_free = descent(tA, a.kmax)
            ipm_after = improving_nodes(tA)
            dirty_end = dirty_set(ref, tA.order, a.seg)
            ipm_in = improving_nodes(tA, [tA.order[p] for p in dirty_end])
            # campaign B: restricted to the grounded dirty region of the kick
            tB = Tour(D, t.order, a.near)
            kick_dirty_pos = {tB.pos[tB.order[p]] for p in dirty}
            moves_B, visits_B = descent(tB, a.kmax, kick_dirty_pos)
            ipm_after_B = improving_nodes(tB)
            with open(a.out, "a") as f:
                f.write(f"{inst}\t{n}\t{seed}\t{a.start}\t{t.cost()-c0}\t{delta/max(1,c0):.4f}\t{gf}\t"
                        f"{t.cost()}\t{moves}\t{ipm_before}\t{ipm_after}\t{same_both}\t"
                        f"{same_both/n:.4f}\t{diam}\t{diam/n:.4f}\t{len(runs)}\t{len(dirty)}\t"
                        f"{len(dirty)/n:.4f}\t{len(dirty_end)}\t{len(dirty_end)/n:.4f}\t{ipm_in}\t"
                        f"{visits_free}\t{visits_B}\t{moves_B}\t{ipm_after_B}\n")
            print(f"  seed {seed:2d}: kick+{t.cost()-c0} G={g} fG={gf} moves={moves} "
                  f"ipm {ipm_before}->{ipm_after} same_both={same_both} "
                  f"runs={len(runs)} dirty={len(dirty)} dirty_end={len(dirty_end)} "
                  f"ipm_in_dirty={ipm_in} | visits free={visits_free} restricted={visits_B} "
                  f"(moves {moves_B}, ipm_after {ipm_after_B})", flush=True)
            if time.time() - t0 > 110:
                print("TIME CAP reached")
                return
    print(f"elapsed {time.time()-t0:.1f}s")


if __name__ == "__main__":
    main()
