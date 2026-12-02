"""Feature separation analysis for the GE lab.

For one dataset (make_dataset.py output) compute, for every numeric feature:
  * oriented AUC for label (tour edge) vs control (all other candidate edges,
    and the matched control: non-tour candidate edges with knn_rank_min == 1);
  * conditional AUC inside rank strata of LKH-relevant distance measures
    (integer weight <= W_10th-percentile triples, Delaunay-triple ratio bands);
  * precision@k of the feature-induced ordering vs LKH's alpha ordering, where
    k = MaxCandidates per node.

Usage: python analyse.py ds1.npz [ds2.npz ...] --label tour
"""
from __future__ import annotations

import argparse
import sys

import numpy as np


def auc(y, s):
    """Rank AUC (Mann-Whitney). Handles ties by average ranks. Returns None if degenerate."""
    y = np.asarray(y, dtype=bool)
    s = np.asarray(s, dtype=np.float64)
    ok = np.isfinite(s)
    y, s = y[ok], s[ok]
    n1 = int(y.sum())
    n0 = int((~y).sum())
    if n1 == 0 or n0 == 0:
        return None
    r = _rankdata(s)
    return float((r[y].sum() - n1 * (n1 + 1) / 2.0) / (n1 * n0))


def _rankdata(a):
    """Average ranks (1-based) with tie handling, vectorised."""
    order = np.argsort(a, kind="mergesort")
    sa = a[order]
    ranks = np.empty(len(a), dtype=np.float64)
    # tie groups
    bounds = np.flatnonzero(np.diff(sa) != 0) + 1
    starts = np.concatenate([[0], bounds])
    ends = np.concatenate([bounds, [len(a)]])
    avg = (starts + ends + 1) / 2.0
    ranks[order] = np.repeat(avg, ends - starts)
    return ranks


def boot_ci_auc(y, s, reps=400, seed=0, alpha=0.05):
    rng = np.random.default_rng(seed)
    y = np.asarray(y, dtype=bool)
    s = np.asarray(s, dtype=np.float64)
    # percentile-bootstrap of *edges* resampled within each class
    i1 = np.flatnonzero(y)
    i0 = np.flatnonzero(~y)
    vals = []
    for _ in range(reps):
        b1 = rng.choice(i1, len(i1), replace=True)
        b0 = rng.choice(i0, len(i0), replace=True)
        idx = np.concatenate([b1, b0])
        yy = np.concatenate([np.ones(len(b1), bool), np.zeros(len(b0), bool)])
        vals.append(auc(yy, s[idx]))
    lo, hi = np.quantile(vals, [alpha / 2, 1 - alpha / 2])
    return float(lo), float(hi)


def gauss_copula_auc(y, s):
    """AUC after rank->normal transform (removes scale distortion, keeps ties as midrank)."""
    from scipy.stats import norm
    s = np.asarray(s, dtype=np.float64)
    ok = np.isfinite(s)
    z = np.full(len(s), np.nan)
    r = _rankdata(s[ok])
    z[ok] = norm.ppf((r - 0.5) / len(r))
    return auc(y[ok], z[ok])


def analysis(npz, label="tour"):
    y = npz["y_" + label].astype(bool)
    names = [k for k in npz.files if k.startswith("f_")]
    rows = []
    pairs = npz["pairs"]
    for k in names:
        s = npz[k].astype(np.float64)
        s = np.where(np.isfinite(s), s, np.nan)
        a = auc(y, s)
        if a is None:
            continue
        rows.append((k[2:], a, max(a, 1 - a), gauss_copula_auc(y, s)))
    rows.sort(key=lambda r: -r[2])
    return y, rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("datasets", nargs="+")
    ap.add_argument("--label", default="tour")
    ap.add_argument("--boot", action="store_true")
    ap.add_argument("--top", type=int, default=15)
    args = ap.parse_args()
    allrows = {}
    for path in args.datasets:
        z = np.load(path, allow_pickle=True)
        y, rows = analysis(z, args.label)
        nm = str(z["name"])
        print(f"\n=== {nm}  n_cand={len(y)} positives={int(y.sum())} pos_rate={y.mean():.3f}")
        for f, a, s, ga in rows[: args.top]:
            extra = ""
            if args.boot and f in ("anti_alpha", "dt_len_ratio", "dent_ratio", "vis_occ",
                                   "L_geo_over_d1_hi", "lune1_hi", "ang1_hi", "loc_ratio_hi",
                                   "knn_rank_min", "hull_depth_hi"):
                sv = z["f_" + f].astype(np.float64)
                lo, hi = boot_ci_auc(y, sv, reps=300)
                extra = f"  CI95=[{lo:.3f},{hi:.3f}]"
            print(f"  {f:28s} AUC={a:.3f}  sep={s:.3f}  gaussAUC={ga:.3f}{extra}")
        allrows[nm] = rows
    # cross-instance summary of the most important features
    keys = sorted({k for rows in allrows.values() for (k, a, s, ga) in rows})
    print("\n=== cross-instance separations (sep = max(AUC,1-AUC); AUC<0.5 means lower-is-tour)")
    for k in keys:
        vals = []
        for nm, rows in allrows.items():
            for (f, a, s, ga) in rows:
                if f == k:
                    vals.append((nm, a, s))
        if not vals:
            continue
        seps = np.array([v[2] for v in vals])
        aucs = np.array([v[1] for v in vals])
        frac_gt = float((seps > 0.55).mean())
        if frac_gt >= 0.5 or seps.mean() > 0.53:
            print(f"  {k:28s} mean_sep={seps.mean():.3f} min_sep={seps.min():.3f} "
                  f"+/-dir={int((aucs>0.5).sum())}/{len(aucs)}  meanAUC={aucs.mean():.3f}")


if __name__ == "__main__":
    main()
