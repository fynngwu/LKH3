"""Stratified diagnosis of geometric features (GE lab).

1. Rank-matched controls: restrict to candidate edges with knn_rank_min in a
   narrow band, so all compared edges have nearly the same distance rank; the
   AUC of every feature then measures information *beyond distance rank*.
2. Alpha-conditional residual: inside each alpha-decile of the candidate set,
   report P(tour edge | feature value high) vs P(tour edge | feature value low).
3. Lune vs alpha table on matched pairs.

Usage: python stratify.py ds1.npz [ds2.npz ...] --label tour
"""
from __future__ import annotations

import sys

import numpy as np

from analyse import auc, _rankdata


FEATS = ["anti_alpha", "circ_r_hi", "L_geo_over_d1_hi", "dt_len_ratio", "lune1_hi",
         "lune2_hi", "luneS2_hi", "luneInTheta_hi", "vis_occ", "vis_gap",
         "ang4_hi", "ang5_hi", "cone_60_lo", "cone_90_mean", "gap12_lo",
         "hull_depth_hi", "dens10_hi", "loc_ratio_hi", "ww_ratio"]


def add_derived(z):
    """Additive weight measures (rank-based, no mean required)."""
    w = z["w_int"].astype(np.float64)
    circ = z["f_circ_r_hi"].astype(np.float64)
    D = {}
    D["ww_ratio"] = circ / np.where(w > 0, w, np.nan)
    return D


def strat_report(path, label="tour"):
    z = np.load(path, allow_pickle=True)
    y = z["y_" + label].astype(bool)
    nm = str(z["name"])
    der = add_derived(z)
    feats = {k[2:]: z[k].astype(np.float64) for k in z.files if k.startswith("f_")}
    feats.update(der)
    rk = z["f_knn_rank_min"].astype(np.float64)
    print(f"\n=== {nm}: {int(y.sum())}/{len(y)} positives")
    print("-- rank-matched bands (tour-edge rate and residual AUCs)")
    for lo, hi in ((1, 2), (2, 4), (4, 8), (8, 16), (16, 99)):
        m = (rk >= lo) & (rk < hi)
        if m.sum() < 50 or y[m].sum() < 5:
            continue
        base = y[m].mean()
        row = []
        for f in ("anti_alpha", "circ_r_hi", "L_geo_over_d1_hi", "lune1_hi", "lune2_hi",
                  "vis_gap", "ang4_hi", "angle_ratio", "ww_ratio"):
            v = feats.get(f)
            if v is None:
                continue
            a = auc(y[m], v[m])
            if a is not None and a > 0.5:
                row.append(f"{f}={a:.2f}")
            elif a is not None:
                row.append(f"{f}={a:.2f}(-)")
        print(f"   rank[{lo},{hi}) n={int(m.sum()):5d} pos_rate={base:.3f}  " + " ".join(row))

    print("-- alpha-decile residual: P(tour | low half) vs P(tour | high half) within decile")
    al = z["f_anti_alpha"].astype(np.float64)
    q = np.quantile(al, np.linspace(0, 1, 11))
    for f in ("circ_r_hi", "L_geo_over_d1_hi", "lune1_hi", "lune2_hi", "vis_gap"):
        v = feats[f]
        diffs = []
        for i in range(10):
            m = (al >= q[i]) & (al <= q[i + 1])
            if m.sum() < 40:
                continue
            med = np.median(v[m])
            hi = m & (v > med)
            lo = m & (v <= med)
            if hi.sum() < 10 or lo.sum() < 10:
                continue
            # orientation: for indicators high=1 means "larger"
            diffs.append(y[hi].mean() - y[lo].mean())
        if diffs:
            print(f"   {f:20s} mean within-decile (rate_high - rate_low) = {np.mean(diffs):+.3f}"
                  f"  (deciles with data: {len(diffs)})")

    print("-- lune vs alpha: candidate edges with lune1 empty")
    for nmf, key in (("lune1_hi", "lune1"), ("lune2_hi", "lune2"), ("luneS2_hi", "luneS2"),
                     ("luneInTheta_hi", "luneInTheta")):
        v = z["f_" + nmf].astype(bool)
        if v.sum() == 0:
            continue
        print(f"   {key:12s} n_empty={int(v.sum()):5d} pos_rate={y[v].mean():.3f} "
              f"| inside  alpha<=quantile(0.5)={(al[v] <= np.quantile(al,0.5)).mean():.3f}")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    label = "tour"
    if "--label" in sys.argv:
        label = sys.argv[sys.argv.index("--label") + 1]
    for p in args:
        strat_report(p, label)
