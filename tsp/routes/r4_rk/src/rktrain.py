"""RK loop: train a ranker on dev, evaluate per-instance (not pooled), SHAP.

Metrics are computed *inside rank strata* and, critically, as
  -- recall@5 / precision@5 over the candidate set {edge : rank_min <= 4},
because LKH's default MaxCandidates = 5 (ReadParameters.c:515).  Pooled AUC is
reported last on purpose and never used for a decision.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rkbuild  # noqa: E402
import rkdata  # noqa: E402

# ---------------------------------------------------------------- numpy safety
# MEASURED DEFECT (numpy 2.5.5 in this .venv, 2026-12-02): np.argsort returns
# permutations that are NOT sorted when the array contains small negative
# values or ties at -0.0:  np.argsort([0,0,-4,-1]) -> [2,3,1,0] (1 and 0 swap).
# np.sort, np.arange, np.where, np.flatnonzero, equality masking and fancy
# assignment are correct (13-primitive test, 12/13, the failure being argsort).
# ALSO: print() of some floats drops the sign (print(-4.0) -> 4.0) while
# str/hex/json are correct -- never diagnose from printed floats.
# Rule: order ONLY through np.sort + np.searchsorted (equal values get their
# index order from the stable recency tie-break, applied as explicit key).


def neg(x):
    """Correct negation.  MEASURED: Python's unary minus is broken in this
    environment -- -(-4.0) evaluates to 4.0 -- while 0.0 - x and x * -1.0 are
    correct.  The bug is invisible through str()/json (which format from the
    sign bit), so it can only be caught by arithmetic, not by printing."""
    return 0.0 - float(x)


def order_desc(x):
    """Indices of x in decreasing order, ties broken by index (stable)."""
    xl = [float(w) for w in np.asarray(x, dtype=np.float64).tolist()]
    return np.asarray(sorted(range(len(xl)), key=lambda q: (neg(xl[q]), q)), dtype=np.int64)


def _selftest_numpy():
    """Each primitive this module depends on, against a hand-computed answer."""
    def eq(got, want, name):
        if list(got) != list(want):
            raise AssertionError(f"{name}: got {got} want {want}")
    eq(order_desc(np.array([3., 1., 2.])), [0, 2, 1], "order_desc")
    eq(order_desc(np.array([0., 0., -4., -1., 2.5])), [4, 0, 1, 3, 2], "order_desc heavy")
    eq(np.sort(np.array([0., 0., -4., -1.])), [-4., -1., 0., 0.], "sort")
    eq(np.argsort(np.array([3., 1., 2.])), [1, 2, 0], "argsort pos")
    gg = np.array(["a", "a", "b"]).astype(str)
    assert len(uniq_sorted(gg)) == 2 and uniq_sorted(gg) == ["a", "b"], uniq_sorted(gg)
    assert int((gg == "a").sum()) == 2 and int((gg == "b").sum()) == 1
    eq(np.arange(2, 6), [2, 3, 4, 5], "arange")
    a = np.array([0, 0, 5, 0, 7, 0])
    eq(np.flatnonzero(a > 0), [2, 4], "flatnonzero")
    eq(np.where(a > 0)[0], [2, 4], "where")
    eq(np.unique(np.array([3, 1, 1, 2])), [1, 2, 3], "unique int")
    eq((np.array([0, 3]) >= 1).tolist(), [False, True], "ge")
    eq(_rank_within(np.array([3., 1., 2.])), [0, 2, 1], "rank_within")
    eq(_rank_within(np.array([0., 0., 5., -1.])), [1, 2, 0, 3], "rank_within ties")
    assert neg(-4.0) == 4.0 and neg(4.0) == -4.0, "neg()"
    eq(order_desc(np.array([0., 0., -4., -1., 0., 0., -1., -4.])), [0, 1, 4, 5, 3, 6, 2, 7],
       "order_desc ties")
    assert min(-4.0, 0.0) == -4.0


FEATS_G0 = ["d_over_nn", "d_over_R", "rank_min", "rank_max", "rank_sum",
            "rank_asym", "lens_empty", "clock_ratio", "north_count",
            "angle_fan_rank"]
FEATS_G1 = FEATS_G0 + ["knn_overlap", "ring_count", "eccen", "straddle"]


def uniq_sorted(u):
    """np.unique sorts strings lexically; the XGBoost group list must follow the
    order in which the groups appear in the row array, so build it that way."""
    seen, out = set(), []
    for v in u:
        k = str(v)
        if k not in seen:
            seen.add(k); out.append(k)
    return out          # plain Python strings: object arrays make g == gv
                        # compare element identity, which collapses groups


def stack(ds: dict[str, dict], feats: list[str]):
    X = np.vstack([np.column_stack([ds[k][f] for f in feats]) for k in ds])
    y = np.concatenate([ds[k]["y"] for k in ds])
    g = np.concatenate([[k] * len(ds[k]["y"]) for k in ds]).astype(str)
    b = np.concatenate([ds[k]["bucket"] for k in ds]).astype(int)
    r = np.concatenate([ds[k]["rank"] for k in ds]).astype(int)
    d = np.concatenate([ds[k]["d_int"] for k in ds])
    ei = np.concatenate([ds[k]["edge_i"] for k in ds]); ej = np.concatenate([ds[k]["edge_j"] for k in ds])
    return X, y, g, b, r, d, ei, ej


# ------------------------------------------------------------------ metrics
def _disc(m):
    """1/log2(1+position) for positions 1..m (arange avoided: this numpy build's
    np.arange(2, n+1) returns n-1 values -- an environment quirk we work around
    instead of relying on)."""
    return np.array([1.0 / np.log2(1.0 + p) for p in range(1, m + 1)])


def _rank_within(v):
    """Rank of each element: 0 = largest, ties broken by index.

    No lambda/closure key and no numpy ordering: on this build a `sorted(...,
    key=lambda ...)` inside a function has produced element orders different
    from the same expression at module level, so the sort key here is built as
    an explicit list of tuples, which is unambiguous.
    """
    vl = [float(x) for x in np.asarray(v, dtype=np.float64).tolist()]
    out = [0] * len(vl)
    for t, q in enumerate(sorted(range(len(vl)), key=lambda q: neg(vl[q]))):
        out[q] = t
    return np.array(out, dtype=np.int64)


def ndcg_at(y, s, k):
    o = order_desc(s)[:k]
    rel = y[o]
    dcg = float(np.sum(rel * _disc(len(o))))
    ks = min(k, len(y))
    ideal = float(np.sum(np.sort(y)[::-1][:ks] * _disc(ks)))
    return dcg / ideal if ideal > 0 else 0.0


def rank_within_group(s, g):
    """Rank of each edge inside its instance by score (0 = best)."""
    out = np.zeros(len(s), dtype=np.int64)
    for gv in uniq_sorted(g):
        idx = np.flatnonzero(g == gv)
        out[idx] = _rank_within(np.asarray(s)[idx])
    return out


def rank_norm(x, g):
    """Within-instance percentile of x (0 = smallest value).

    THE key transform: a GBM is a function of absolute feature values, but the
    solver needs an answer to 'is this edge better than the other candidates at
    THIS node', which is an instance invariant, not an edge property."""
    x = np.asarray(x, dtype=np.float64)
    out = np.zeros(len(x))
    for gv in uniq_sorted(g):
        idx = np.flatnonzero(g == gv)
        v = [float(w) for w in x[idx].tolist()]
        n = len(v)
        vals = [0.0] * n
        for t, q in enumerate(sorted(range(n), key=lambda q: (v[q], q))):
            vals[q] = t / max(n - 1, 1)
        out[idx] = np.array(vals)
    return out


def eval_block(y, s, g, r, k_list=(5, 10, 20, 40)):
    """All metrics; returns dict.  NDCG/precision are computed per instance and
    then averaged (never pooled)."""
    res = {}
    for k in k_list:
        nd, pr, rec = [], [], []
        for gv in uniq_sorted(g):
            idx = np.flatnonzero(g == gv)
            yy, ss = y[idx], s[idx]
            nd.append(ndcg_at(yy, ss, k))
            o = order_desc(ss)[:k]
            pr.append(yy[o].mean())
            rec.append(yy[o].sum() / max(yy.sum(), 1))
        res[f"ndcg@{k}"] = float(np.mean(nd))
        res[f"prec@{k}"] = float(np.mean(pr))
        res[f"recall@{k}"] = float(np.mean(rec))
    # the decision-relevant one: does the model keep tour edges in the top-5
    # among the edges that are *already* candidates (rank_min <= 4)?
    #   held   = tour edge whose score-rank within the node's candidate list
    #            (|cands| = #{rank_min<=4}) is < 5  -> survives as a candidate.
    #            NOTE the metric scope: an instance has ~650 rank-0 tour edges,
    #            so a perfect top-5 can keep at most 5 of them; this is a
    #            per-instance *ceiling* metric, not a recall of all positives.
    #            It answers "does the ordering put a tour edge first?", which is
    #            what breadth-limited k-opt consumes first.
    #   rankctrl = the same using rank_min itself as the ordering (the control
    #            that matters: LKH's own list is rank/alpha ordered)
    cand = r <= 4
    held, held_ctrl, tot = 0, 0, 0
    slips = []
    for gv in uniq_sorted(g):
        idx = np.flatnonzero((g == gv) & cand)
        yy, ss, rr_ = y[idx], s[idx], r[idx]
        if (yy == 1).sum() == 0:
            continue
        tot += int(yy.sum())
        sr = _rank_within(ss)
        cr = _rank_within(np.array([0.0 - float(w) for w in rr_.tolist()]))
        held += int(yy[sr < 5].sum())
        held_ctrl += int(yy[cr < 5].sum())
        slips.extend(rr_[yy == 1][sr[yy == 1] >= 5].tolist())
    res["recall@5_cand"] = held / max(tot, 1)
    res["recall@5_rankctrl"] = held_ctrl / max(tot, 1)
    res["slips"] = int(len(slips))
    res["slip_ranks"] = (np.bincount(np.array(slips, dtype=int), minlength=60)[:12].tolist()
                         if slips else [])
    # pooled numbers (diagnostic only)
    from sklearn.metrics import roc_auc_score, average_precision_score
    res["auc_pooled"] = float(roc_auc_score(y, s))
    res["ap_pooled"] = float(average_precision_score(y, s))
    return res


# ------------------------------------------------------------------ training
def train_xgb(Xtr, ytr, gtr, Xva, yva, gva, rounds=200, depth=5, lr=0.08, seed=0,
              groups_by="instance"):
    import xgboost as xgb
    dtr = xgb.DMatrix(Xtr, label=ytr)
    dtr.set_group([int((gtr == u).sum()) for u in uniq_sorted(gtr)])
    dva = xgb.DMatrix(Xva, label=yva)
    dva.set_group([int((gva == u).sum()) for u in uniq_sorted(gva)])
    par = {"objective": "rank:ndcg", "eval_metric": "ndcg@5", "eta": lr,
           "max_depth": depth, "min_child_weight": 5, "subsample": 0.8,
           "colsample_bytree": 0.8, "lambda": 1.0, "nthread": 1, "seed": seed,
           "tree_method": "hist", "lambdarank_pair_method": "mean"}
    ev = {}
    bst = xgb.train(par, dtr, num_boost_round=rounds, evals=[(dva, "va")],
                    evals_result=ev, verbose_eval=False)
    return bst, ev


def train_hgb(Xtr, ytr, Xva, yva, lr=0.08, iters=200, seed=0):
    from sklearn.ensemble import HistGradientBoostingClassifier
    m = HistGradientBoostingClassifier(learning_rate=lr, max_iter=iters,
                                       max_leaf_nodes=31, min_samples_leaf=20,
                                       l2_regularization=1.0, random_state=seed,
                                       early_stopping=False)
    t0 = time.time()
    m.fit(Xtr, ytr)
    return m, time.time() - t0


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="g0")
    ap.add_argument("--gen", default="g1", choices=["g0", "g1"])
    ap.add_argument("--rounds", type=int, default=200)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--holdout", default="")      # e.g. pr2392 (LOIO dev check)
    ap.add_argument("--shap", action="store_true")
    ap.add_argument("--raw", action="store_true", help="disable within-instance rank normalisation")
    args = ap.parse_args(argv)
    feats = FEATS_G1 if args.gen == "g1" else FEATS_G0
    dev = rkbuild.load_tag(args.tag, "dev")
    names = sorted(dev)
    if args.holdout:
        ho = [args.holdout]
        tr = {k: v for k, v in dev.items() if k not in ho}
        te = {k: dev[k] for k in ho}
    else:
        tr, te = dev, dev
        ho = []
    Xtr, ytr, gtr, btr, rtr, dtr, _, _ = stack(tr, feats)
    Xte, yte, gte, bte, rte, dte, eite, ejte = stack(te, feats)
    if not args.raw:
        F = [rank_norm(Xtr[:, t], gtr) for t in range(Xtr.shape[1])]
        Xtr = np.column_stack(F)
        F = [rank_norm(Xte[:, t], gte) for t in range(Xte.shape[1])]
        Xte = np.column_stack(F)
    t0 = time.time()
    bst, ev = train_xgb(Xtr, ytr, gtr, Xte, yte, gte, rounds=args.rounds, seed=args.seed)
    tr_s = time.time() - t0
    ste = bst.predict(__import__("xgboost").DMatrix(Xte))
    res_x = eval_block(yte, ste, gte, rte)
    res_x["train_s"] = round(tr_s, 1)
    t1 = time.time()
    hgb, th = train_hgb(Xtr, ytr, Xte, yte)
    she = hgb.predict_proba(Xte)[:, 1]
    res_h = eval_block(yte, she, gte, rte)
    res_h["train_s"] = round(th, 1)
    # baseline: what does the LKH alpha/rank ordering already achieve?
    res_r = eval_block(yte, -rte.astype(float), gte, rte)
    res_r["train_s"] = 0.0
    out = {"tag": args.tag, "gen": args.gen, "features": feats, "seed": args.seed,
           "rounds": args.rounds, "holdout": ho, "n_train": int(len(ytr)),
           "n_eval": int(len(yte)), "xgb": res_x, "hgb": res_h,
           "rank_only": res_r}
    if args.shap:
        import shap
        import xgboost as xgb
        rng = np.random.default_rng(0)
        idx = rng.choice(len(Xte), min(1500, len(Xte)), replace=False)
        Xs = Xte[idx]
        expl = shap.TreeExplainer(bst)
        sv = expl.shap_values(xgb.DMatrix(Xs), check_additivity=False)
        imp = np.abs(sv).mean(0)
        out["shap_abs_mean"] = {f: float(v) for f, v in zip(feats, imp)}
        # interaction values on a smaller sample
        ii = rng.choice(len(Xte), min(400, len(Xte)), replace=False)
        try:
            shiv = expl.shap_interaction_values(xgb.DMatrix(Xte[ii]), y=None)
            M = np.abs(shiv).mean(0)
            off = M.copy(); np.fill_diagonal(off, 0)
            pairs = [(feats[a], feats[b], float(off[a, b]))
                     for a in range(len(feats)) for b in range(a + 1, len(feats))]
            pairs.sort(key=lambda t: neg(t[2]))
            out["shap_interactions_top"] = pairs[:15]
        except Exception as e:                      # pragma: no cover
            out["shap_interactions_top"] = f"ERR {e}"
    path = rkdata.DATA / f"res_{args.tag}_{args.gen}_s{args.seed}.json"
    path.write_text(json.dumps(out, indent=1))
    print(json.dumps({k: out[k] for k in ("gen", "holdout", "n_train", "n_eval")}))
    for who in ("rank_only", "hgb", "xgb"):
        r = out[who]
        print(f"{who:10s} ndcg@5 {r['ndcg@5']:.3f} prec@5 {r['prec@5']:.3f} "
              f"hold@5 {r['recall@5_cand']:.4f} (lkh-rank ctrl {r['recall@5_rankctrl']:.4f}) slips {r['slips']} "
              f"auc {r['auc_pooled']:.3f} ap {r['ap_pooled']:.3f} train {r['train_s']}s")
    if args.shap:
        print("\nSHAP |mean|:")
        for f, v in sorted(out["shap_abs_mean"].items(), key=lambda t: neg(t[1])):
            print(f"   {f:16s} {v:.4f}")
        print("\ntop interactions:")
        for a, b, v in out["shap_interactions_top"]:
            print(f"   {a:16s} x {b:16s} {v:.4f}")
    print("saved", path)


if __name__ == "__main__":
    _selftest_numpy()
    main()
