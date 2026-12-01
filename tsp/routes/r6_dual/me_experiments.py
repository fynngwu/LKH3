#!/usr/bin/env python3
"""M-E experiments: certified edge exclusion via the Held-Karp 1-tree dual,
alpha-nearness = MST forcing sensitivity, exact small-n validation.

Produces JSON/CSV under tsp/runs/r6dual/me/ ; commands in the notebook.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tsp" / "routes" / "r6_dual"))
sys.path.insert(0, str(ROOT / "tsp"))
import me_dual as M  # noqa: E402

OUT = ROOT / "tsp" / "runs" / "r6dual" / "me"
OUT.mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------------------------
# 1-tree primitives with pi (raw distance units)
# ---------------------------------------------------------------------------

def one_tree_rooted(D: np.ndarray, pi: np.ndarray, v: int):
    """Classic min 1-tree rooted at v under transformed costs r=c+pi_i+pi_j.
    Returns (transformed cost, dad array for V\\{v}, list of v-edges)."""
    n = len(D)
    R = D + pi[:, None] + pi[None, :]
    idx = [i for i in range(n) if i != v]
    sub = R[np.ix_(idx, idx)]
    m = len(idx)
    INF = np.inf
    in_tree = np.zeros(m, dtype=bool)
    in_tree[0] = True
    best = sub[0].copy()
    best[0] = INF
    dad_local = np.zeros(m, dtype=np.int64)
    cost = 0.0
    for _ in range(m - 1):
        cand = np.where(in_tree, INF, best)
        j = int(np.argmin(cand))
        cost += cand[j]
        in_tree[j] = True
        upd = (~in_tree) & (sub[j] < best)
        best[upd] = sub[j][upd]
        dad_local[upd] = j
    dad = np.full(n, v, dtype=np.int64)
    for li, gi in enumerate(idx):
        dad[gi] = idx[dad_local[li]] if li > 0 else v
    vcosts = R[v, idx]
    order = np.argsort(vcosts)
    e1, e2 = idx[order[0]], idx[order[1]]
    cost += vcosts[order[0]] + vcosts[order[1]]
    return cost, dad, [(v, e1), (v, e2)]


def lb_rooted(D, pi, v):
    c, dad, _ = one_tree_rooted(D, pi, v)
    return c - 2.0 * pi.sum()


def best_rooted_bound(D, pi, roots=None):
    roots = range(len(D)) if roots is None else roots
    best = -np.inf
    bestv = -1
    for v in roots:
        val = lb_rooted(D, pi, v)
        if val > best:
            best, bestv = val, v
    return best, bestv


def subgradient_ascent(D: np.ndarray, ub: float, root: int = 0, max_iter: int = 4000,
                       seed: int = 0):
    """Maximize LB_root(pi) = min-1tree_r - 2 sum pi by subgradient ascent.
    Returns (best_pi, best_lb, trace)."""
    n = len(D)
    pi = np.zeros(n)
    c, dad, _ = one_tree_rooted(D, pi, 0)
    lb = c - 2 * pi.sum()
    best_lb, best_pi = lb, pi.copy()
    norm0 = max(1.0, abs(ub - lb))
    t = 0.5 * max(1.0, norm0 / n)  # heuristic initial step
    period = max(20, n)
    no_improve = 0
    trace = []
    for it in range(max_iter):
        # degrees from current min 1-tree at best_pi (use current pi)
        c, dad, vedges = one_tree_rooted(D, pi, root)
        deg = np.zeros(n, dtype=np.float64)
        for i in range(n):
            if i != root:
                deg[i] += 1
                deg[dad[i]] += 1
        for a, b in vedges:
            deg[a] += 1
            deg[b] += 1
        g = deg - 2.0
        norm = float((g * g).sum())
        lb = c - 2 * pi.sum()
        if lb > best_lb + 1e-9:
            best_lb, best_pi = lb, pi.copy()
            no_improve = 0
        else:
            no_improve += 1
        trace.append((it, best_lb, norm, t))
        if norm == 0:
            break
        if no_improve >= period:
            t *= 0.5
            period *= 2
            no_improve = 0
            if t < 1e-3:
                break
        pi = pi + t * g
    # final polish: recompute best bound over all roots for best_pi
    lb_all, v_best = best_rooted_bound(D, best_pi)
    return best_pi, best_lb, lb_all, v_best, trace


# ---------------------------------------------------------------------------
# forcing sensitivity (exact formulas, classic rooted family)
# ---------------------------------------------------------------------------

def mst_all(D, pi):
    """Minimum spanning tree over all nodes under r=c+pi_i+pi_j.
    Returns (cost, dad (root=0), deg)."""
    n = len(D)
    R = D + pi[:, None] + pi[None, :]
    cost, dad, deg = M.mst_prim(R, 0)
    dad[0] = -1
    return cost, dad, deg, R


def path_max(R: np.ndarray, dad: np.ndarray, a: int, b: int) -> float:
    """max transformed edge cost on a-b path in the tree given by dad."""
    n = len(dad)
    # depth
    depth = np.full(n, -1, dtype=np.int64)
    depth[0] = 0
    for x in range(n):
        if depth[x] >= 0:
            continue
        chain = []
        y = x
        while y >= 0 and depth[y] < 0:
            chain.append(y)
            y = int(dad[y])
        base = depth[y] if y >= 0 else -1
        for z in reversed(chain):
            base += 1
            depth[z] = base
    best = -np.inf
    x, y = a, b
    while depth[x] > depth[y]:
        best = max(best, R[x, dad[x]])
        x = int(dad[x])
    while depth[y] > depth[x]:
        best = max(best, R[y, dad[y]])
        y = int(dad[y])
    while x != y:
        best = max(best, R[x, dad[x]], R[y, dad[y]])
        x = int(dad[x])
        y = int(dad[y])
    return float(best)


def alpha_lkh(D, pi):
    """LKH-style alpha for every unordered pair: r_e - max_{path in MST(all)} r.
    alpha = 0 for MST edges. Returns (alpha matrix, MST dad, MST cost)."""
    n = len(D)
    cost, dad, deg, R = mst_all(D, pi)
    alpha = np.full((n, n), np.nan)
    mst_edges = set()
    for x in range(1, n):
        mst_edges.add((min(x, dad[x]), max(x, dad[x])))
    for a in range(n):
        for b in range(a + 1, n):
            if (a, b) in mst_edges:
                alpha[a, b] = alpha[b, a] = 0.0
            else:
                alpha[a, b] = alpha[b, a] = R[a, b] - path_max(R, dad, a, b)
    return alpha, dad, cost


def forcing_gain_rooted(D, pi, v, edges):
    """Delta_e = LB_e(pi,v) - LB(pi,v) for a list of edges (0-based tuples).
    Returns dict edge -> delta, and (LB, dad, vedges)."""
    c, dad, vedges = one_tree_rooted(D, pi, v)
    R = D + pi[:, None] + pi[None, :]
    lb = c - 2 * pi.sum()
    vd = sorted([(R[v, x], x) for _, x in [(v, x) for (a, b) in vedges for x in [b]]])
    d1 = vd[0][0]
    d2 = vd[1][0]
    mst_edges = set()
    for x in range(len(D)):
        if x != v and x != -1:
            mst_edges.add((min(x, dad[x]), max(x, dad[x])))
    out = {}
    for (a, b) in edges:
        if a > b:
            a, b = b, a
        if a == v or b == v:
            x = b if a == v else a
            others = [d for (d, y) in vd if y != x]
            best_other = others[0]
            lb_e = (c - d1 - d2) + R[v, x] + best_other - 2 * pi.sum()
        elif (a, b) in mst_edges:
            lb_e = lb  # e is in the tree part: no gain
        else:
            mx = path_max(R, dad, a, b)
            lb_e = lb + max(0.0, R[a, b] - mx)
        out[(a, b)] = float(lb_e - lb)
    return out, lb


# ---------------------------------------------------------------------------
# experiment: exact small-n optimal tours, exclusion power, counterexamples
# ---------------------------------------------------------------------------

def optimal_edges(D):
    F, tour = M.held_karp(D)
    n = len(D)
    es = set()
    for a, b in zip(tour, tour[1:] + tour[:1]):
        es.add((min(a, b), max(a, b)))
    return F, es, tour


def run_instance(D: np.ndarray, name: str):
    n = len(D)
    opt, opt_edges, tour = optimal_edges(D)
    pi, lb0, lb_max, v_best, trace = subgradient_ascent(D, opt, max_iter=3000)
    # classic rooted bound at pi (we use v=0 for the forcing formula; also max over v)
    lb = lb_rooted(D, pi, 0)
    alpha, dad, mst_cost = alpha_lkh(D, pi)
    R = D + pi[:, None] + pi[None, :]
    rows = []
    # certified exclusion: delta > UB - LB (UB = opt for research; also epsilon-UB)
    all_edges = [(a, b) for a in range(n) for b in range(a + 1, n)]
    deltas, lb_forcing = forcing_gain_rooted(D, pi, 0, all_edges)
    for eps in (0.0, 0.005, 0.01, 0.02):
        ub = opt * (1 + eps)
        thr = ub - lb_forcing
        excl = [e for e, d in deltas.items() if d > thr]
        n_opt_excl = sum(1 for e in excl if e in opt_edges)
        rows.append(dict(instance=name, n=n, opt=opt, ub_eps=eps,
                         lb=lb_forcing, ub=ub, threshold=thr,
                         n_edges=len(all_edges), n_excluded=len(excl),
                         n_opt_excluded=n_opt_excl))
    # naive reduced-cost criterion: r_e > UB - LB (claimed exclusion); count violations
    naive_rows = []
    for eps in (0.0, 0.005, 0.01, 0.02):
        ub = opt * (1 + eps)
        thr = ub - lb_forcing
        viol = 0
        n_naive = 0
        for (a, b) in all_edges:
            if R[a, b] > thr:
                n_naive += 1
                if (a, b) in opt_edges:
                    viol += 1
        naive_rows.append(dict(instance=name, ub_eps=eps, n_naive=n_naive,
                               n_opt_violations=viol))
    # alpha-based naive criterion: alpha > 0 => not optimal
    n_opt_alpha_pos = sum(1 for (a, b) in opt_edges if alpha[a, b] > 0)
    # score comparison for optimal-edge prediction: AUC-like
    def auc(scores, labels):
        # scores: dict edge -> score (higher = more likely optimal); labels set
        pos = [scores[e] for e in labels]
        neg = [scores[e] for e in scores if e not in labels]
        pos = np.array(pos); neg = np.array(neg)
        if len(pos) == 0 or len(neg) == 0:
            return None
        # rank-based AUC (higher score -> optimal): AUC = P(score_pos > score_neg)
        gt = (pos[:, None] > neg[None, :]).mean()
        eq = (pos[:, None] == neg[None, :]).mean()
        return float(gt + 0.5 * eq)
    auc_alpha = auc({(a, b): -alpha[a, b] for a in range(n) for b in range(a + 1, n)}, opt_edges)
    auc_delta = auc({(a, b): -deltas[(a, b)] for a in range(n) for b in range(a + 1, n)}, opt_edges)
    auc_redcost = auc({(a, b): -R[a, b] for a in range(n) for b in range(a + 1, n)}, opt_edges)
    auc_len = auc({(a, b): -D[a, b] for a in range(n) for b in range(a + 1, n)}, opt_edges)
    summary = dict(instance=name, n=n, opt=opt, lb=lb_forcing, lb_root0=lb,
                   lb_max_roots=lb_max, v_best=v_best,
                   gap_pct=100 * (opt - lb_forcing) / opt,
                   alpha_opt_positive=n_opt_alpha_pos,
                   auc_alpha=auc_alpha, auc_forcing_delta=auc_delta,
                   auc_reduced_cost=auc_redcost, auc_length=auc_len,
                   exclusion=rows, naive=naive_rows)
    return summary, trace


def main():
    results = []
    # Eulerian / uniform random small instances
    seeds = list(range(8))
    for n in (9, 10, 11, 12):
        for seed in seeds:
            D = M.random_euclidean(n, seed)
            name = f"rand_n{n}_s{seed}"
            s, _ = run_instance(D, name)
            results.append(s)
            print(json.dumps({k: s[k] for k in ("instance", "n", "opt", "lb",
                                               "gap_pct", "alpha_opt_positive",
                                               "auc_alpha", "auc_forcing_delta",
                                               "auc_reduced_cost", "auc_length")}),
                  flush=True)
    p = OUT / "small_random.json"
    p.write_text(json.dumps(results, indent=1))
    print("saved", p)


if __name__ == "__main__":
    main()
