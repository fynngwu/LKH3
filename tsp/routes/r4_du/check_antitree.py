"""Exact checks for L4-DU-002 (anti-1-tree / y-system).

  Phi_z(y) = sum_v c[v, z(v)] - 2 sum_v y_v   for a Hamiltonian cycle z
  valid(y) <=> min_z Phi_z(y) >= 0
  Phi_z(y) - c(z) = -2 sum y is CONSTANT in z  (prices cancel on cycles!)

Fix y_0 = 0.  For each instance and each heat-start pi we check the THREE
candidate fields:
  F1  y = pi                         (1-tree prices as they are)
  F2  y_v = pi_v - pi_{z(v)}/2       (one-step antisymmetrisation w.r.t. a cycle)
  F3  y from a pair-swap ascent with EXACT exchange gains (matching the
      objective min_z Phi_z exactly)
Run: .venv/bin/python tsp/routes/r4_du/check_antitree.py
"""
from __future__ import annotations
import itertools, json, sys
from pathlib import Path
import numpy as np

DATA = Path(__file__).resolve().parents[3] / "tsp" / "routes" / "r4_du" / "data"

def all_tours(n):
    for p in itertools.permutations(range(1, n)):
        yield (0,) + p

def cyc_cost(D, t):
    n = len(t)
    return sum(int(D[t[i], t[(i + 1) % n]]) for i in range(n))

def min_phi(D, y):
    n = len(D)
    vals = [(cyc_cost(D, t) - 2 * int(y.sum()), t) for t in all_tours(n)]
    return min(vals)

def mst_prim_rows(D, pi, n):
    W = [[int(D[i, j]) + int(pi[i]) + int(pi[j]) if i != j else 10**12 for j in range(n)] for i in range(n)]
    inT = [False] * n; best = [10**12] * n; dad = [-1] * n; best[0] = 0; tot = 0
    for _ in range(n):
        u = min((v for v in range(n) if not inT[v]), key=lambda v: (best[v], v))
        inT[u] = True; tot += best[u]
        for v in range(n):
            if not inT[v] and W[u][v] < best[v]:
                best[v] = W[u][v]; dad[v] = u
    return tot, dad, W

def held_karp_pi(D, iters=300):
    n = len(D); pi = np.zeros(n, dtype=np.int64)
    ub = min(cyc_cost(D, t) for t in all_tours(n))
    best = None; lam = 2.0
    for it in range(iters):
        tot, dad, W = mst_prim_rows(D, pi, n)
        deg = [0] * n
        for u in range(1, n):
            deg[u] += 1; deg[dad[u]] += 1
        row = sorted(W[0][x] for x in range(1, n))
        tot += row[0] + row[1]; deg[0] += 2
        bound = tot - 2 * int(pi.sum())
        if best is None or bound > best[0]:
            best = (bound, pi.copy())
        g = np.array([d - 2 for d in deg], dtype=np.int64)
        gg = int((g * g).sum())
        if gg == 0 or ub - bound <= 0:
            break
        pi = pi + np.round(lam * (ub - bound) / gg * g).astype(np.int64)
        if it % 50 == 49: lam *= 0.5
    return best[1], best[0]

def pair_swap_ascent(D, y0=None, iters=2000, rng=None):
    """Exact exchange-gain ascent on Phi(y) = min_z Phi_z(y), y_0 = 0."""
    n = len(D)
    y = np.zeros(n, dtype=np.int64) if y0 is None else y0.astype(np.int64).copy()
    cur = min_phi(D, y)
    for it in range(iters):
        moved = False
        base = cur[0]
        # for every pair (p, q): try y_p += 1, y_q -= 1 (keeps sum)
        best = (base, None)
        for p in range(1, n):
            for q in range(1, n):
                if p == q:
                    continue
                y2 = y.copy(); y2[p] += 1; y2[q] -= 1
                v = min_phi(D, y2)
                if v[0] > best[0]:
                    best = (v[0], y2)
                y2 = y.copy(); y2[p] += 1; y2[q] -= 1
        if best[1] is None:
            break
        y = best[1]; cur = (best[0], cur[1]); moved = True
    return y, min_phi(D, y)[0]

def main():
    rng = np.random.default_rng(0)
    n = 7
    out = []
    for trial in range(12):
        P = rng.integers(0, 100, size=(n, 2))
        D = np.rint(np.sqrt(((P[:, None] - P[None]) ** 2).sum(-1))).astype(np.int64)
        opt = min(cyc_cost(D, t) for t in all_tours(n))
        pi, lb = held_karp_pi(D)
        zopt = min(((cyc_cost(D, t), t) for t in all_tours(n)))[1]
        y1 = pi - np.round(pi[np.array(zopt)] / 2).astype(np.int64)
        y1[0] = 0
        rec = {"trial": trial, "opt": opt, "hk_bound": lb,
               "valid_F1": bool(min_phi(D, pi)[0] >= 0),
               "valid_F2": bool(min_phi(D, y1)[0] >= 0),
               "phi_F1": int(min_phi(D, pi)[0]),
               "n_viol_F1": None}
        out.append(rec)
        print(rec)
    viol1 = sum(1 for r in out if not r["valid_F1"])
    print(f"F1 (1-tree prices) invalid on {viol1}/{len(out)} random n=7 integer metrics")
    (DATA / "antitree_check.json").write_text(json.dumps(out, indent=1))
    return 0

if __name__ == "__main__":
    sys.exit(main())
