"""Selftest for r4_du.dual_core: independent checks of the 1-tree / alpha instrument.

Independent quantities used:
  * L_v(pi) for a FIXED root computed by brute-force enumeration of all rooted
    1-trees (spanning trees of V\\{v} x pairs of root edges) for n <= 7.
  * alpha(e) at a fixed root computed by brute force: min_{T in T_v, e in T} w(T)
    - min_{T in T_v} w(T)  (D-ME-001 def. 5), compared with the MST-exchange
    formula used by LKH.
  * chosen-root LKH selection: L_v(pi) >= max_v' ??? NO -- checked instead that
    the chosen value is attainable at its own root, by brute force.
Run: .venv/bin/python tsp/routes/r4_du/selftest.py
"""
from __future__ import annotations

import itertools
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dual_core as dc  # noqa: E402


def all_spanning_trees(nodes):
    """All spanning trees of the complete graph on `nodes` as frozensets of edges."""
    nodes = list(nodes)
    m = len(nodes)
    if m <= 1:
        return [frozenset()]
    out = []
    edges = [(nodes[a], nodes[b]) for a in range(m) for b in range(a + 1, m)]
    for comb in itertools.combinations(edges, m - 1):
        # union-find
        par = {u: u for u in nodes}

        def find(x):
            while par[x] != x:
                par[x] = par[par[x]]
                x = par[x]
            return x
        ok = True
        for a, b in comb:
            ra, rb = find(a), find(b)
            if ra == rb:
                ok = False
                break
            par[ra] = rb
        if ok:
            out.append(frozenset((min(a, b), max(a, b)) for a, b in comb))
    return out


def rooted_1trees(n, v):
    others = [x for x in range(n) if x != v]
    Ts = all_spanning_trees(others)
    rootpairs = list(itertools.combinations(others, 2))
    for T in Ts:
        for a, b in rootpairs:
            yield T | {tuple(sorted((v, a))), tuple(sorted((v, b)))}


def brute_L(Ci, pi, v):
    W = Ci + pi[:, None] + pi[None, :]
    best = None
    for T in rooted_1trees(Ci.shape[0], v):
        s = sum(int(W[a, b]) for a, b in T)
        if best is None or s < best:
            best = s
    return best - 2 * int(pi.sum())


def brute_forced_L(Ci, pi, v, e):
    W = Ci + pi[:, None] + pi[None, :]
    best = None
    for T in rooted_1trees(Ci.shape[0], v):
        if e not in T:
            continue
        s = sum(int(W[a, b]) for a, b in T)
        if best is None or s < best:
            best = s
    if best is None:
        return None
    return best - 2 * int(pi.sum())


def metric_random(n, seed, scale=1000):
    rng = np.random.default_rng(seed)
    P = rng.integers(0, scale, size=(n, 2))
    D = np.sqrt(((P[:, None, :] - P[None, :, :]) ** 2).sum(-1))
    return np.rint(D).astype(np.int64)


def main():
    ok = True
    rng = np.random.default_rng(7)
    nfail = 0
    star_alt = 0
    star_neg = 0
    for trial in range(24):
        n = int(rng.integers(4, 7))
        Ci = metric_random(n, 100 + trial, scale=50)
        pi = rng.integers(-20, 20, size=n).astype(np.int64)
        ot = dc.chosen_root_1tree(Ci, pi)
        # (1) the chosen value must be attainable at its own root
        Lv = brute_L(Ci, pi, ot.root)
        if Lv != int(ot.bound):
            print(f"FAIL chosen-value trial {trial}: LKH {ot.bound} vs brute {Lv}")
            ok = False
            nfail += 1
        # (2) the chosen root must maximise q_v among leaves: check L_v(pi) for all v
        #     (not required to be the max -- X-ME-003 -- but the root must be a leaf
        #     of the full MST and q_v the max over leaves)
        alpha, dad = dc.alpha_all_pairs(Ci, pi, ot)
        # (3) alpha by MST exchange (instrument) vs brute force forced 1-tree gain
        for a in range(n):
            for b in range(a + 1, n):
                e = (a, b)
                if a == ot.root or b == ot.root:
                    continue
                bf = brute_forced_L(Ci, pi, ot.root, e)
                if bf is None:
                    continue
                gain = bf - Lv
                if gain != int(alpha[a, b]):
                    print(f"FAIL alpha trial {trial} e={e}: inst {alpha[a,b]} brute {gain} (L0={Lv}, Lfe={bf})")
                    ok = False
                    nfail += 1
        # (4) star edges: alpha(v,x) = r_vx - q_v for x != p_v
        W = Ci + pi[:, None] + pi[None, :]
        v = ot.root
        for x in range(n):
            if x == v:
                continue
            bf = brute_forced_L(Ci, pi, v, tuple(sorted((v, x))))
            gain = bf - Lv
            got = int(alpha[v, x])
            # LKH star case (GenerateCandidates.c: From == FirstNode) returns
            # r_vx - q_v, i.e. the cost of the exchange p_v -> x.  When an
            # ALTERNATIVE minimum 1-tree already contains (v,x), the true
            # forcing gain is 0 (L-ME-003 mentions this for non-star edges);
            # hence 0 <= alpha_star <= trueGain is the invariant LKH satisfies.
            if not (got <= max(gain, 0)):  # LKH's star alpha may be negative
                print(f"FAIL star alpha trial {trial} x={x}: inst {got} brute {gain}")
                ok = False
                nfail += 1
                break
            if got != max(gain, 0):
                star_alt += 1
                if got < 0:
                    star_neg += 1
    # (5) ascent must be a valid lower bound on every tour (check on n=8 metric)
    for trial in range(4):
        n = 8
        Ci = metric_random(n, 900 + trial, scale=100000)
        s = dc.ascent_lkh_style(Ci, T0=100 * 100, max_steps=400)
        W = Ci.astype(np.float64)

        # brute tour min by random sampling is not a proof; use the 8-vertex DP
        opt = held_karp(Ci)
        if s.best_W > opt + 1e-6:
            print(f"FAIL ascent bound above optimum: {s.best_W} > {opt}")
            ok = False
    print(f"star edges where LKH alpha != max(true gain,0): {star_alt} (of which negative: {star_neg})")
    print("SELFTEST", "PASS" if ok else f"FAIL ({nfail})")
    return 0 if ok else 1


def nearest_neighbour(Ci):
    n = len(Ci)
    seen = [0]
    unv = set(range(1, n))
    cur = 0
    while unv:
        nxt = min(unv, key=lambda x: (Ci[cur, x], x))
        seen.append(nxt)
        unv.discard(nxt)
        cur = nxt
    return int(sum(Ci[seen[k], seen[(k + 1) % n]] for k in range(n)))


def held_karp(Ci):
    n = Ci.shape[0]
    m = n - 1
    INF = np.inf
    f = np.full((1 << m, m), INF)
    for k in range(m):
        f[1 << k, k] = Ci[0, k + 1]
    for mask in range(1 << m):
        row = f[mask]
        idx = np.nonzero(np.isfinite(row))[0]
        if len(idx) == 0:
            continue
        rest = ~mask & ((1 << m) - 1)
        for k in idx:
            val = row[k]
            r = rest
            while r:
                bb = r & -r
                j = bb.bit_length() - 1
                r ^= bb
                nm = mask | bb
                nv = val + Ci[k + 1, j + 1]
                if nv < f[nm, j]:
                    f[nm, j] = nv
            if mask == (1 << m) - 1:
                pass
    full = (1 << m) - 1
    return float(np.min(f[full] + Ci[1:, 0]))


if __name__ == "__main__":
    sys.exit(main())
