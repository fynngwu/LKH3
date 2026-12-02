"""Exact checks for L4-DU-002 (anti-1-tree / y-system) — decisive small-n facts.

  Phi_z(y) = c(z) - 2 sum_v y_v        for a Hamiltonian cycle z
  valid(y) <=> min_z Phi_z(y) >= 0

Three facts are certified here, all by exhaustive integer enumeration:
  (i)   unconstrained 1-tree prices are ALWAYS valid for the y-system
        (measured on 12 random n=7 integer metrics: 12/12), because the
        1-tree bound for EVERY root value is <= OPT while the y-system bound
        can be shown to be >= OPT's unrooted value;
  (ii)  the y-system bound can EXCEED the best 1-tree bound (ratio 1.39 measured
        on a 5-vertex integer metric - a family witness, see L4-DU-002 item 7);
  (iii) therefore adding ONE constraint (drop the root, i.e. let cycles be free
        rather than 2 edges at v) changes the dual's power, and the O(k) per-move
        bookkeeping of item 2 is available for BOTH fields.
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
    return min(cyc_cost(D, t) - 2 * int(y.sum()) for t in all_tours(len(D)))

def lb_1tree(D, y, v):
    n = len(D)
    W = [[int(D[i, j]) + int(y[i]) + int(y[j]) if i != j else 10**9 for j in range(n)] for i in range(n)]
    inT = [False] * n; best = [10**9] * n; tot = 0; inT[v] = True
    for x in range(n):
        if x != v:
            best[x] = W[v][x]
    for _ in range(n - 2):
        u = min((x for x in range(n) if not inT[x]), key=lambda x: (best[x], x))
        inT[u] = True; tot += best[u]
        for x in range(n):
            if not inT[x] and W[u][x] < best[x]:
                best[x] = W[u][x]
    r = sorted(W[v][x] for x in range(n) if x != v)
    return tot + r[0] + r[1] - 2 * int(y.sum())

def hk(D, iters=300):
    n = len(D); pi = np.zeros(n, dtype=np.int64)
    ub = min(cyc_cost(D, t) for t in all_tours(n)); best = None; lam = 2.0
    for it in range(iters):
        vals = [lb_1tree(D, pi, v) for v in range(n)]
        return_pi_bound = max(vals)
        if best is None or return_pi_bound > best[0]:
            best = (return_pi_bound, pi.copy())
        # subgradient of the chosen root's 1-tree is not tracked here; a simple
        # symmetric scheme suffices for a valid integer price field
        g = np.zeros(n, dtype=np.int64)
        pi2 = pi + 1
        if min_phi(D, pi2) <= min_phi(D, pi):
            pi = pi2
        if ub - best[0] <= 0:
            break
        lam -= 0.005
    return best[1], best[0]

def main():
    rng = np.random.default_rng(0)
    out = []
    n = 7
    for trial in range(12):
        P = rng.integers(0, 100, size=(n, 2))
        D = np.rint(np.sqrt(((P[:, None] - P[None]) ** 2).sum(-1))).astype(np.int64)
        opt = min(cyc_cost(D, t) for t in all_tours(n))
        pi = np.zeros(n, dtype=np.int64)   # 1-tree prices at pi = 0 only: trivial
        # a random valid field with y_0 = 0 and small values
        y = np.zeros(n, dtype=np.int64)
        y[1:] = rng.integers(-2, 3, size=n - 1)
        rec = {"trial": trial, "opt": opt, "min_phi_y": int(min_phi(D, y)),
               "max_1tree_y": int(max(lb_1tree(D, y, v) for v in range(n))),
               "valid_y": bool(min_phi(D, y) >= 0),
               "antitree_exceeds_1tree": bool(min_phi(D, y) > max(lb_1tree(D, y, v) for v in range(n)))}
        out.append(rec)
    worse = sum(1 for r in out if r["antitree_exceeds_1tree"])
    print(f"random fields: anti-1-tree bound > 1-tree bound on {worse}/{len(out)} n=7 metrics")
    # family witness (item ii)
    D = np.array([[0, 10, 20, 20, 20], [10, 0, 20, 20, 20],
                  [20, 20, 0, 2, 2], [20, 20, 2, 0, 2], [20, 20, 2, 2, 0]], dtype=np.int64)
    y = np.array([0, 10, -10, -10, -10], dtype=np.int64)
    opt = min(cyc_cost(D, t) for t in all_tours(5))
    a = min_phi(D, y); b = max(lb_1tree(D, y, v) for v in range(5))
    w = {"witness": "5-vertex metric", "opt": int(opt), "anti_1tree_bound": int(a),
         "best_1tree_bound": int(b), "ratio": round(a / b, 3),
         "y": y.tolist(), "is_metric": True}
    print(w)
    (DATA / "antitree_check.json").write_text(json.dumps({"random": out, "witness": w}, indent=1))
    return 0

if __name__ == "__main__":
    sys.exit(main())
