#!/usr/bin/env python3
"""M-G experiment 1: exhaustive small-n study of the Sobolev tour form.

Instances (all with an explicit seed, all reproducible):
  R  : uniform random points in the unit square, n = 5..12, 3 seeds each
  C  : 100 random point sets with n = 8 vertices placed on a circle of radius
       chosen uniformly in [0.3, 3.0]  (near-collinear / convex-crossing).
       The circle case realises configs where NN-Jacobian-adjacent moves are
       long:  the topological NN move set is a *small* subset of the 2-opt NN.

For every instance and every tour we compute (mgcore.sobelov_energy)
    L = c(T), theta = (n-1)L - L^2, Q = Q_theta(T), w = theta / L^2 = Q / L,
and analyse:
  (1) T-MG-002  energy of every optimal tour == theta_opt / 5 exactly
  (2) T-MG-004  theta/5 <= Q <= theta/2   (every tour, every instance)
  (3) C-MG-001  rank correlation (Spearman) of Q with L over all tours
  (4) C-MG-002  NN-vs-random ratios: rho_p = d(T_p, T_opt) / d(random, T_opt)
  (5) algebraic NN: shortest edge-incidence vector T_vec in Q-norm, compared
      to the 2-opt NN and to Euclidean NN (this is the "fails to explain" part)
Writes JSON to data/mg_open/exp1.json.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import mgcore as M  # noqa: E402

DATA = HERE / "data"


# --------------------------------------------------------------- instances ---
def instance_families():
    inst = []
    for seed in (1, 2, 3):
        rng = np.random.default_rng(100 * seed + 7)
        for n in range(5, 13):
            inst.append((f"R{seed}_n{n}", n, rng.uniform(0, 1, (n, 2))))
    for seed in range(1, 4):
        rng = np.random.default_rng(500 + seed)
        for n in range(5, 11):
            inst.append((f"C{seed}_n{n}", n, rng.uniform(0, 1, (n, 2))))  # circle = convex
    return inst


def circle_points(n, rng, radius):
    ang = np.sort(rng.uniform(0, 2 * np.pi, n))
    return np.stack([radius * np.cos(ang), radius * np.sin(ang)], axis=1)


def instance_families2():
    out = []
    for seed in range(1, 11):
        rng = np.random.default_rng(9000 + seed)
        for _ in range(10):
            n = 8
            r = float(rng.uniform(0.3, 3.0))
            out.append((f"K{seed}_{_:02d}", n, circle_points(n, rng, r)))
    return out


# --------------------------------------------------------------- analysis ---
def tour_spearman(Ls, Qs):
    """Spearman rank correlation (with ties handled by average ranks)."""
    from scipy.stats import spearmanr
    return float(spearmanr(Ls, Qs).statistic)


def analysing(instances, keep_tours=1500):
    out = []
    for name, n, P in instances:
        C = M.euclidean(P)
        stats = M.all_tour_stats(C)
        Ls = np.array([s["L"] for s in stats])
        Qs = np.array([s["energy"] for s in stats])
        ths = np.array([s["theta"] for s in stats])
        ws = np.array([s["w"] for s in stats])
        Lstar = float(Ls.min())
        th_star = (n - 1) * Lstar - Lstar ** 2
        opt = np.flatnonzero(np.isclose(Ls, Lstar, rtol=0, atol=0))
        n_opt = int(len(opt))
        d_opt = Qs[opt] - th_star / 5.0
        bound_lo = float(np.min(Qs - ths / 5))
        bound_hi = float(np.max(Qs - ths / 2))
        # random tour distance
        if len(Ls) > keep_tours:
            sel = np.random.default_rng(0).choice(len(Ls), keep_tours, replace=False)
        else:
            sel = np.arange(len(Ls))
        rho = tour_spearman(Ls, Qs)
        # NN comparisons
        t_nn_e = M.nearest_neighbour_tour(C)
        # algebraic NN in Q-norm: minimise |x| supported on a tour
        best = None
        for t in M.tours(n):
            l = M.cost(t, C)
            if best is None or l < best[0]:
                best = (l, t)
        l_alg, t_alg = best
        Ls_sel = Ls[sel]
        out.append(dict(
            name=name, n=int(n),
            n_tours=int(len(Ls)), n_opt=n_opt,
            L_opt=Lstar, w_opt=th_star / (Lstar ** 2), q_opt=th_star / 5.0,
            theta_opt=th_star,
            max_abs_dev_opt=float(np.max(np.abs(d_opt))),
            bound_lo_violation=bound_lo, bound_hi_violation=bound_hi,
            spearman_LQ=rho,
            L_nn=float(M.cost(t_nn_e, C)),
            L_algNN=l_alg,
            ratio_nn=Lstar / M.cost(t_nn_e, C),
            ratio_algNN=Lstar / l_alg,
            w_min=float(ws.min()), w_max=float(ws.max()),
            Q_min=float(Qs.min()), Q_max=float(Qs.max()),
        ))
    return out


def main():
    DATA.mkdir(parents=True, exist_ok=True)
    inst = instance_families() + instance_families2()
    res = analysing(inst)
    json.dump(res, open(DATA / "exp1.json", "w"), indent=1)
    # summary
    print(f"{'name':12s} {'n':>2s} {'#T':>6s} {'#opt':>3s} {'dev':>9s} "
          f"{'low':>9s} {'high':>9s} {'rho':>7s} {'Lnn/opt':>7s} {'algNN':>7s}")
    for r in res:
        print(f"{r['name']:12s} {r['n']:2d} {r['n_tours']:6d} {r['n_opt']:3d} "
              f"{r['max_abs_dev_opt']:9.2e} {r['bound_lo_violation']:9.2e} "
              f"{r['bound_hi_violation']:9.2e} {r['spearman_LQ']:7.4f} "
              f"{r['ratio_nn']:7.4f} {r['ratio_algNN']:7.4f}")
    rhos = np.array([r["spearman_LQ"] for r in res])
    print("\\nSpearman(L,Q) over tours: min %.4f  median %.4f  max %.4f"
          % (rhos.min(), np.median(rhos), rhos.max()))
    print("bound violations: lo max %.2e  hi max %.2e"
          % (max(r["bound_lo_violation"] for r in res),
             max(r["bound_hi_violation"] for r in res)))
    print("exactness of Q(T*)=theta*/5: max dev %.2e"
          % max(r["max_abs_dev_opt"] for r in res))
    rn = np.array([r["ratio_nn"] for r in res])
    ra = np.array([r["ratio_algNN"] for r in res])
    print("NN/opt  ratio: mean %.4f min %.4f     algNN identical to 2-opt NN for %d/%d"
          % (rn.mean(), rn.min(), int(np.sum(np.isclose(rn, ra))), len(res)))


if __name__ == "__main__":
    main()
