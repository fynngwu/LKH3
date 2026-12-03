"""a3exp — main experiments for route A3, second launch.

Cells (each prints a small table; every number in the records comes from here):

  A  S1 vs S2 discrimination        : gap frequency & size on random instances
  B  per-block loss table n=6..8    : S1/S2 losses of the optimum, buckets
  C  problem-level loss table       : n=12..16 (dp_locked, opt_dp)
  D  predictability test            : local features vs losses, cross-validated
  E  monotonicity equality cases    : adding locks, when does the value not move
  F  split-landscape (T5-A3-001)    : refreeze gain per block, full enumeration

Usage:
    cd <repo> && PYTHONPATH=. .venv/bin/python -m tsp.routes.r5_a3.a3exp A
"""
from __future__ import annotations

import itertools
import json
import random
import sys
import time
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np

from tsp.routes.r5_a3 import a3core as A
from tsp.routes.r5_a3 import a3lemma as L
from tsp.routes.r5_a3 import a3loss as G

INF = float("inf")


# ---------------------------------------------------------------------------
# instances
# ---------------------------------------------------------------------------
def inst(rng: random.Random, npr, n: int, metric: str, lo=0, hi=None) -> np.ndarray:
    hi = 20 if hi is None else hi
    while True:
        pts = npr.randint(lo, hi, size=(n, 2))
        if metric == "l1":
            return A.mat_l1(pts)
        try:
            return A.mat_euclid_exact(pts)
        except ValueError:
            continue


def rand_blocks(rng, n, sizes=(2, 3)) -> List[List[int]]:
    return A.random_partition(rng, n, sizes)


# ---------------------------------------------------------------------------
# cell A: S1 (fixed internal linearization) vs S2 (free internal)
# ---------------------------------------------------------------------------
def cellA(n_instances=300, seed=7) -> Dict:
    rng, npr = random.Random(seed), np.random.RandomState(seed)
    rows = []
    for it in range(n_instances):
        n = rng.choice([6, 7, 8])
        metric = "l1" if it % 3 else "euclid"
        C = inst(rng, npr, n, metric)
        sizes = rng.choice([(2,), (3,), (2, 2), (2, 3)])
        blocks = rand_blocks(rng, n, sizes)
        s2 = G.s2_min(C, blocks)                    # contiguous-tour enumeration
        s1 = G.s1_min_fixed_orient(C, blocks)       # given linearization
        mp = G.minplus_block_cycle(C, blocks)       # interface composition
        o = A.opt_enum(C)
        rows.append(dict(it=it, n=n, metric=metric, sizes=tuple(sorted(len(b) for b in blocks)),
                         s1=s1, s2=s2, minplus=mp, opt=o,
                         s1_ok=(s1 == s2), s2_ok=(mp == s2)))
    n_tot = len(rows)
    n_has3 = sum(1 for r in rows if max(r["sizes"]) >= 3)
    gap = [r for r in rows if r["s1"] > r["s2"]]
    gap3 = [r for r in gap if max(r["sizes"]) >= 3]
    no3gap = [r for r in gap if max(r["sizes"]) < 3]
    print("=== cell A: S1 (fixed internal path) vs S2 (free internal) ===")
    print("instances %d  (blocks with a size-3 block: %d / all-size-2: %d)"
          % (n_tot, n_has3, n_tot - n_has3))
    print("min-plus interface composition == contiguous enumeration on %d/%d"
          % (sum(r["s2_ok"] for r in rows), n_tot))
    print("S1 > S2 on %d / %d instances (%.1f%%); every gap has a size>=3 block: %s"
          % (len(gap), n_tot, 100.0 * len(gap) / n_tot, not no3gap))
    if gap:
        d = [r["s1"] - r["s2"] for r in gap]
        print("gap size: min %d, median %d, max %d, mean %.2f"
              % (min(d), int(np.median(d)), max(d), float(np.mean(d))))
        print("gap on all-size-2 instances: %d (must be 0)" % len(no3gap))
        ex = max(gap, key=lambda r: r["s1"] - r["s2"])
        print("largest gap instance: n=%d sizes=%s S1=%d S2=%d opt=%d" %
              (ex["n"], ex["sizes"], ex["s1"], ex["s2"], ex["opt"]))
        print("  gaps by block size multiset:", _count([r["sizes"] for r in gap]))
    return dict(n=n_tot, gap=len(gap), gap3=len(gap3), gap_nosize3=len(no3gap),
                minplus_ok=sum(r["s2_ok"] for r in rows),
                gap_sizes=_count([r["sizes"] for r in gap]))


def _count(xs) -> str:
    d: Dict = {}
    for x in xs:
        d[x] = d.get(x, 0) + 1
    return ", ".join("%s:%d" % (k, v) for k, v in sorted(d.items(), key=lambda t: str(t[0])))


# ---------------------------------------------------------------------------
# cell B: per-block loss of the optimum, n = 6..8, all partitions of size 2..4
# ---------------------------------------------------------------------------
def cellB(n_instances=40, seed=11) -> Dict:
    """For every instance and every partition, for the (a) optimal tour and
    (b) worst tour, compute per-block losses in S1 (path-lock) and S2 (local
    fixed-port formula), bucketed by block size."""
    rng, npr = random.Random(seed), np.random.RandomState(seed)
    buckets: Dict = {}
    zero_frac: Dict = {}
    sep = {"S1": [], "S2": []}
    sep_disc = {"S1": 0, "S2": 0}
    for it in range(n_instances):
        n = rng.choice([6, 7, 8])
        C = inst(rng, npr, n, "l1" if it % 2 else "euclid")
        o = A.opt_enum(C)
        worst = max(A.cost_of_seq(C, t) for t in A.enum_tours(n))
        blocks = rand_blocks(rng, n, (2, 3))
        tours = [t for t in A.enum_tours(n) if A.cost_of_seq(C, t) == o]
        Topt = tours[0]
        Tworst = max(A.enum_tours(n), key=lambda t: A.cost_of_seq(C, t))
        for tag, T in (("opt", Topt), ("worst", Tworst)):
            for b in blocks:
                lS1 = G.loss_s1_pathlock(C, T, b)
                lS2 = G.loss_s2_fixed(C, T, b)
                key = (tag, len(b))
                buckets.setdefault(key, []).append((lS1, lS2))
        # separability test: per-block ports fixed vs all ports fixed jointly
        F = set()
        ports = []
        for b in blocks:
            path = G.internal_path(Topt, b)
            F |= {A.e(path[i], path[i + 1]) for i in range(len(path) - 1)}
            ports.append(G.block_ports(Topt, b))
        pS2 = A.enum_locked(C, F) - o                    # internal paths frozen
        lsum = sum(G.loss_s1_class(C, Topt, b) for b in blocks)
        ljoint = pS2 - o
        sep["S1"].append((lsum, ljoint))
        # exact path-lock of every block jointly (S1 fixed internal path)
        Ffull = set(F)
        for b, (p, q) in zip(blocks, ports):
            path = G.internal_path(Topt, b)
            Ffull |= {A.e(p, path[0]), A.e(path[-1], q)}
        pfull = A.enum_locked(C, Ffull) - o
        lsumfull = sum(G.loss_s1_pathlock(C, Topt, b) for b in blocks)
        sep["S2"].append((lsumfull, pfull))
        if lsum == ljoint:
            sep_disc["S1"] += 1
        if lsumfull == pfull:
            sep_disc["S2"] += 1
    print("=== cell B: per-block loss of a fixed tour, n=6..8, %d instances ===" % n_instances)
    print("%-6s %-3s %5s %6s %6s %6s %6s %6s" %
          ("tour", "|B|", "n", "S1mean", "S1max", "S1=0%", "S2mean", "S2=0%"))
    for key in sorted(buckets):
        v = buckets[key]
        s1 = [x for x, _ in v]
        s2 = [y for _, y in v]
        print("%-6s %-3d %5d %6.2f %6d %5.0f%% %6.2f %5.0f%%" %
              (key[0], key[1], len(v), np.mean(s1), max(s1), 100.0 * sum(1 for x in s1 if x == 0) / len(s1),
               np.mean(s2), 100.0 * sum(1 for y in s2 if y == 0) / len(s2)))
    add = [a for a, b in sep["S1"]]
    joi = [b for a, b in sep["S1"]]
    sav = [b for a, b in sep["S2"]]
    print("losses additive?  per-block S1 (internal paths only): sum==joint on %d/%d"
          % (sep_disc["S1"], n_instances))
    print("  joint S1 path-lock loss vs sum of per-block: mean joint %.2f vs mean sum %.2f; sum>=joint on %d/%d"
          % (np.mean(sav), np.mean(add), sum(1 for x, y in sep["S2"] if x >= y), n_instances))
    print("  per-block full path-lock: sum==joint on %d/%d" % (sep_disc["S2"], n_instances))
    return dict(sep_ok=sep_disc["S1"], n=n_instances)


# ---------------------------------------------------------------------------
# cell C: problem-level loss tables n = 12..16 (exact via dp_locked / opt_dp)
# ---------------------------------------------------------------------------
def cellC(n_per_size=8, seed=21, sizes_n=(12, 14, 16)) -> Dict:
    rng, npr = random.Random(seed), np.random.RandomState(seed)
    rows = []
    t0 = time.time()
    for n in sizes_n:
        for it in range(n_per_size):
            C = inst(rng, npr, n, "l1" if it % 2 else "euclid", 0, 25)
            o = A.opt_dp(C)
            for bsz in (2, 3):
                blocks = rand_blocks(rng, n, (bsz,))
                # S1: freeze the incumbent internal path of every block
                F = set()
                T = min(A.enum_tours(n) if n <= 9 else [None], default=None)
                # no enumeration at n>9: freeze the blocks' own list order
                for b in blocks:
                    for i in range(len(b) - 1):
                        F.add(A.e(b[i], b[i + 1]))
                s1 = A.dp_locked(C, F)
                # S2: contiguous-tour optimum by DP over blocks with free internals
                s2 = s2_by_dp(C, blocks)
                rows.append(dict(n=n, bsz=bsz, opt=o, s1=s1, s2=s2,
                                 l1=s1 - o, l2=s2 - o))
    print("=== cell C: problem-level loss, n=12..16, exact DP (%.1fs) ===" % (time.time() - t0))
    print("%-3s %-3s %6s %8s %8s %8s %8s %8s %6s" %
          ("n", "|B|", "N", "opt_med", "S1_med", "S2_med", "loss1_med", "loss2_med", "gap%"))
    for n in sizes_n:
        for bsz in (2, 3):
            v = [r for r in rows if r["n"] == n and r["bsz"] == bsz]
            if not v:
                continue
            g = sum(1 for r in v if r["s1"] > r["s2"])
            print("%-3d %-3d %6d %8.0f %8.0f %8.0f %8.2f %8.2f %5.0f%%" %
                  (n, bsz, len(v), np.median([r["opt"] for r in v]),
                   np.median([r["s1"] for r in v]), np.median([r["s2"] for r in v]),
                   np.median([r["l1"] for r in v]), np.median([r["l2"] for r in v]),
                   100.0 * g / len(v)))
    return dict(rows=len(rows))


def s2_by_dp(C: np.ndarray, blocks: Sequence[Sequence[int]]) -> int:
    """S2 optimum by Held-Karp over blocks with two-port states.

    State (visited mask, current block j, entry port e, exit port f); cost = the
    cost of the prefix up to and including block j.  Transitions from mask to
    mask|{j2} only (j2 not in mask), so a fresh array per mask is built
    (never mutating a mask that may already have been scanned).  Close from the
    exit port f of the last block back to the *entry* port e of the first block.

    BUG HISTORY (2026-12-03, this route): three earlier versions of this
    function were wrong -- (i) mutating future states in place while iterating
    masks in increasing integer order, so a mask already scanned could receive
    states afterwards; (ii) an unintended doubled loop over orientations;
    (iii) using unordered interface keys and then iterating "both orientations".
    All three were caught by cross-checking against ``a3loss.s2_min``
    (contiguous-tour enumeration), never by the DP alone.  The cross-check is in
    ``a3selftest``.
    """
    k = len(blocks)
    M = [G.iface_sym(C, b) for b in blocks]      # ordered keys (e, f), e != f
    INF = float("inf")
    full = (1 << k) - 1
    # dp[mask][j] = {(e, f): cost} ; mask contains j
    dp: List[Dict[Tuple[int, int], Dict[Tuple[int, int], int]]] = [[] for _ in range(1 << k)]
    for mask in range(1 << k):
        dp[mask] = [dict() for _ in range(k)]
    for j in range(k):
        b = list(blocks[j])
        if len(b) == 1:
            dp[1 << j][j][(b[0], b[0])] = 0
        else:
            dp[1 << j][j].update(M[j])
    for mask in range(1, 1 << k):
        for j in range(k):
            if not (mask >> j) & 1:
                continue
            d = dp[mask][j]
            if not d:
                continue
            for j2 in range(k):
                if (mask >> j2) & 1:
                    continue
                nm = mask | (1 << j2)
                tgt = dp[nm][j2]
                b2 = list(blocks[j2])
                if len(b2) == 1:
                    z = b2[0]
                    for (e, f), v in d.items():
                        cand = v + int(C[f, z])
                        if cand < tgt.get((z, z), INF):
                            tgt[(z, z)] = cand
                else:
                    for (e, f), v in d.items():
                        row = C[f]
                        for (e2, f2), v2 in M[j2].items():
                            cand = v + int(row[e2]) + v2
                            if cand < tgt.get((e2, f2), INF):
                                tgt[(e2, f2)] = cand
    best = INF
    for j in range(k):
        for (e, f), v in dp[full][j].items():
            cand = v + int(C[f, e])
            if cand < best:
                best = cand
    return int(best)


# ---------------------------------------------------------------------------
# cell D: predictability of per-block loss from local data only
# ---------------------------------------------------------------------------
FEATS = ["sz", "defi", "int_inc", "int_best", "mingap", "pmin", "gap_ratio", "edge_med"]


def features(C: np.ndarray, tour: Sequence[int], block: Sequence[int]) -> List[float]:
    """Local features of one block on an incumbent tour: the block's own internal
    path, its own port vertices, and the *edges* of the block (no reference
    optimum, no global quantities)."""
    blk = list(block)
    p, q = G.block_ports(tour, block)
    path = G.internal_path(tour, block)
    int_inc = A.cost_of_seq(C, path) - int(C[path[0], path[-1]])
    M = G.iface(C, blk)
    best_pair = min(M.values())
    int_best = int_inc + best_pair
    # cheapest single 'gap': cheapest edge of the block
    esz = [int(C[blk[i], blk[j]]) for i in range(len(blk)) for j in range(i + 1, len(blk))]
    return [float(len(blk)), float(len(blk) - 1), float(int_inc), float(int_best),
            float(min(esz)), float(min(int(C[p, blk[i]]) for i in range(len(blk)))),
            float(int_inc) / max(1, min(esz)),
            float(np.median(esz))]


def cellD(n_instances=120, seed=31) -> Dict:
    rng, npr = random.Random(seed), np.random.RandomState(seed)
    X, yS1, yS2, grp = [], [], [], []
    for it in range(n_instances):
        n = rng.choice([6, 7, 8])
        metric = "l1" if it % 3 else "euclid"
        C = inst(rng, npr, n, metric)
        o = A.opt_enum(C)
        blocks = rand_blocks(rng, n, rng.choice([(2, 3), (2, 2), (3,)]))
        tours = [t for t in A.enum_tours(n) if A.cost_of_seq(C, t) == o]
        for T in tours:
            for b in blocks:
                X.append(features(C, T, b))
                yS1.append(G.loss_s1_pathlock(C, T, b))
                yS2.append(G.loss_s2_fixed(C, T, b))
                grp.append(it)
    X = np.array(X, float)
    yS1 = np.array(yS1, float)
    yS2 = np.array(yS2, float)
    grp = np.array(grp)
    print("=== cell D: predictability of per-block loss from local data only ===")
    print("rows %d (block portraits), distinct instances %d" % (len(X), len(set(grp))))
    print("base rate: S1 loss zero %d/%d, S2 local loss zero %d/%d"
          % (int(np.sum(yS1 == 0)), len(yS1), int(np.sum(yS2 == 0)), len(yS2)))
    res = {}
    for name, y in (("S1_pathlock", yS1), ("S2_fixedport", yS2)):
        for use in ("block_only", "all"):
            cols = FEATS[:5] if use == "block_only" else FEATS
            r = _cv_regress(X, y, grp, [FEATS.index(f) for f in cols])
            res[(name, use)] = r
            print("  %-13s %-11s groupCV R2=%+.3f  spearman=%.3f  MAE=%.2f (sd y %.2f)"
                  % (name, use, r["r2"], r["spearman"], r["mae"], float(np.std(y))))
    # classification: is the loss zero?
    for name, y in (("S1_pathlock", yS1), ("S2_fixedport", yS2)):
        acc = _cv_classify(X, (y == 0).astype(int), grp)
        print("  %-13s zero/nonzero: groupCV accuracy %.3f (majority baseline %.3f)"
              % (name, acc, max(np.mean(y == 0), np.mean(y != 0))))
    return res


def _cv_regress(X, y, grp, cols) -> Dict:
    """Leave-one-instance-out ridge regression; reports R2, Spearman, MAE."""
    ids = sorted(set(grp.tolist()))
    pred = np.zeros_like(y)
    for g in ids:
        tr = grp != g
        te = ~tr
        if te.sum() == 0:
            continue
        Xtr, ytr = X[tr][:, cols], y[tr]
        Xte = X[te][:, cols]
        mu, sd = Xtr.mean(0), Xtr.std(0)
        sd[sd == 0] = 1.0
        Ztr = np.c_[np.ones(tr.sum()), (Xtr - mu) / sd]
        Zte = np.c_[np.ones(te.sum()), (Xte - mu) / sd]
        lam = 1e-2 * len(Ztr)
        w = np.linalg.solve(Ztr.T @ Ztr + lam * np.eye(Ztr.shape[1]), Ztr.T @ ytr)
        pred[te] = Zte @ w
    ss_res = float(np.sum((y - pred) ** 2))
    ss_tot = float(np.sum((y - y.mean()) ** 2)) or 1.0
    r2 = 1 - ss_res / ss_tot
    try:
        from scipy.stats import spearmanr
        sp = float(spearmanr(y, pred).statistic)
    except Exception:
        sp = float(np.corrcoef(np.argsort(np.argsort(y)), np.argsort(np.argsort(pred)))[0, 1])
    return dict(r2=r2, spearman=sp, mae=float(np.mean(np.abs(y - pred))))


def _cv_classify(X, y, grp) -> float:
    ids = sorted(set(grp.tolist()))
    hit = tot = 0
    for g in ids:
        tr = grp != g
        te = ~tr
        if te.sum() == 0 or len(set(y[tr].tolist())) < 2:
            continue
        # nearest-centroid on standardised features (local, cheap)
        mu, sd = X[tr].mean(0), X[tr].std(0)
        sd[sd == 0] = 1.0
        Ztr = (X[tr] - mu) / sd
        Zte = (X[te] - mu) / sd
        c1 = Ztr[y[tr] == 1].mean(0) if (y[tr] == 1).any() else None
        c0 = Ztr[y[tr] == 0].mean(0) if (y[tr] == 0).any() else None
        if c1 is None or c0 is None:
            continue
        d1 = ((Zte - c1) ** 2).sum(1)
        d0 = ((Zte - c0) ** 2).sum(1)
        p = (d1 < d0).astype(int)
        hit += int((p == y[te]).sum())
        tot += int(te.sum())
    return hit / max(1, tot)


# ---------------------------------------------------------------------------
# cell E: monotonicity of locking and its equality conditions
# ---------------------------------------------------------------------------
def cellE(n_instances=60, seed=41) -> Dict:
    """Enumerate lock sets F (subsets of a fixed universe) and verify
      (1) F subset G  =>  omega(G) subset omega(F)  (nested feasible sets),
      (2) L(G) >= L(F)  (monotone value, None = +inf),
      (3) every strict increase is witnessed by a tour that contains F but not G,
      (4) every equality L(G) == L(F) has an optimal F-tour disjoint from G\\F.
    """
    rng, npr = random.Random(seed), np.random.RandomState(seed)
    chk = dict(pairs=0, nested=0, monotone=0, growth_witnessed=0, equality_witnessed=0,
               equal=0, growth=0)
    bad = []
    for it in range(n_instances):
        n = rng.choice([6, 7])
        C = inst(rng, npr, n, "l1" if it % 2 else "euclid")
        # universe: edges of a random tour, plus a random extra edge
        T = list(rng.choice(list(A.enum_tours(n))))
        U = list(A.tour_edges(T))
        if len(U) > 6:
            U = rng.sample(U, 6)
        tours = list(A.enum_tours(n))
        for r in range(len(U) + 1):
            for sub in itertools.combinations(U, r):
                F = frozenset(sub)
                omega_F = [t for t in tours if F <= A.tour_edges(t)]
                LF = A.enum_locked(C, F)
                for g in U:
                    if g in F:
                        continue
                    Gs = F | {g}
                    if any(max(g) >= n for x in [g]):
                        pass
                    omega_G = [t for t in tours if Gs <= A.tour_edges(t)]
                    LG = A.enum_locked(C, Gs)
                    chk["pairs"] += 1
                    if set(map(A.tour_edges, omega_G)) <= set(map(A.tour_edges, omega_F)):
                        chk["nested"] += 1
                    else:
                        bad.append(("nest", n, sorted(F), g))
                    lf = INF if LF is None else LF
                    lg = INF if LG is None else LG
                    if lg >= lf:
                        chk["monotone"] += 1
                    else:
                        bad.append(("mono", n, sorted(F), g, LF, LG))
                    if lg > lf:
                        chk["growth"] += 1
                        # witness: an F-optimal tour that does not contain Gs
                        best_F = [t for t in omega_F if A.cost_of_seq(C, t) == LF]
                        if any(not (Gs <= A.tour_edges(t)) for t in best_F):
                            chk["growth_witnessed"] += 1
                        else:
                            bad.append(("growth-nw", n, sorted(F), g))
                    else:
                        chk["equal"] += 1
                        # equality condition: some F-optimal tour avoids g
                        best_F = [t for t in omega_F if A.cost_of_seq(C, t) == LF]
                        if any(not (Gs <= A.tour_edges(t)) for t in best_F):
                            chk["equality_witnessed"] += 1
                        else:
                            bad.append(("eq-nw", n, sorted(F), g))
    print("=== cell E: monotonicity of locking, n=6..7 ===")
    for k in ("pairs", "nested", "monotone", "growth", "equal", "growth_witnessed", "equality_witnessed"):
        print("  %-20s %d" % (k, chk[k]))
    print("  violations %d" % len(bad))
    for b in bad[:5]:
        print("   ", b)
    return dict(chk, bad=len(bad))


# ---------------------------------------------------------------------------
# cell F: split-landscape -- can a split repair a forced lock?  Full enumeration
# ---------------------------------------------------------------------------
def cellF(seed=51) -> Dict:
    """Small exact landscape: opt -> coarse locked (S1) -> split-and-refreeze ->
    exact relock.  Uses full enumeration on n=6 partitions into 2 blocks of 3."""
    rng, npr = random.Random(seed), np.random.RandomState(seed)
    rows = []
    for it in range(60):
        n = 6
        C = inst(rng, npr, n, "l1" if it % 2 else "euclid")
        lines = [[0, 1, 2], [3, 4, 5]]
        Fh = frozenset(x for b in lines for x in (A.e(b[0], b[1]), A.e(b[1], b[2])))
        o = A.opt_enum(C)
        Lh = A.enum_locked(C, Fh)
        blocks = [b for b in lines]
        s2 = G.s2_min(C, blocks)
        # T5: refreeze gain at block level
        best_one = INF
        for b in blocks:
            nb = [x for x in lines if x is not b]
            v = G.s2_min(C, nb)
            best_one = min(best_one, v - s2)
        # F5: vertex-level refinement of the worst block (split one line)
        splits = []
        for b in lines:
            for x in b:
                rest = [v for v in b if v != x]
                nb = [rest] + [y for y in lines if y is not b]
                splits.append(G.s2_min(C, nb))
        v3 = min(splits) if splits else None
        rows.append(dict(opt=o, L_s1=Lh, s2=s2, best_one=best_one, v3=v3))
    print("=== cell F: coarse landscapes on n=6, 2 lines of 3 (60 instances) ===")
    tot = len(rows)
    print("  s2 == opt              : %d/%d" % (sum(1 for r in rows if r["s2"] == r["opt"]), tot))
    print("  L(S1 line-lock) - s2   : median %d, max %d, zero %d/%d" %
          (int(np.median([r["L_s1"] - r["s2"] for r in rows])),
           max(r["L_s1"] - r["s2"] for r in rows),
           sum(1 for r in rows if r["L_s1"] == r["s2"]), tot))
    print("  T5 refreeze gain (s2 - best_one): median %d, max %d, wasted(0) %d/%d" %
          (int(np.median([r["s2"] - r["best_one"] for r in rows])),
           max(r["s2"] - r["best_one"] for r in rows),
           sum(1 for r in rows if r["s2"] == r["best_one"]), tot))
    print("  F5 split-of-a-line repair (v3 - s2): median %d, max %d, zero %d/%d" %
          (int(np.median([r["v3"] - r["s2"] for r in rows])),
           max(r["v3"] - r["s2"] for r in rows),
           sum(1 for r in rows if r["v3"] == r["s2"]), tot))
    print("  s2 == opt after choosing best 2-line partition? (harder; see a3strat)")
    return dict(n=tot)


CELLS = dict(A=cellA, B=cellB, C=cellC, D=cellD, E=cellE, F=cellF)

if __name__ == "__main__":
    which = sys.argv[1:] or list(CELLS)
    for w in which:
        CELLS[w]()
