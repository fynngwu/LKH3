"""R3 (struct-stats): backbone / consensus statistics across independent searches.

Collections:
  dev    : 10 seeds (8 for n>=2400) of default LKH-3 at the dev-ladder budget
  synth  : 6 seeds of default LKH-3 with MAX_TRIALS=n (uniform/exact-grid/
           jittered-grid/clustered law-fitting instances)
  <name>__<cfg> : same but with CANDIDATE_SET_TYPE=quad5/nn5/delaunay

Measures per collection:
  * cost spread, edge-set pairwise common / symmetric difference / Jaccard,
  * backbone edges (present in all runs; present in a majority),
  * consensus-vs-consensus disagreement D_k for k-run consensuses (majority
    rule) built from disjoint run groups, k = 2, 3, 4,
  * per-edge stability and its correlation with geometric edge features
    (from edge_laws per-edge CSVs when available).

Usage: .venv/bin/python backbone.py [--set dev|synth|all]
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import acquire as A  # noqa: E402
import graphs as G  # noqa: E402
import tspio as T  # noqa: E402

FAMILY = {"eil101": "tsplib", "pr1002": "tsplib", "pr2392": "tsplib",
          "pcb3038": "tsplib", "fnl4461": "tsplib",
          "u1k": "uniform", "u5k": "uniform",
          "c1k": "clustered", "c5k": "clustered", "g1k": "grid"}


def edges_of(tour: list[int]) -> frozenset[tuple[int, int]]:
    n = len(tour)
    return frozenset((min(tour[i], tour[(i + 1) % n]),
                      max(tour[i], tour[(i + 1) % n])) for i in range(n))


def load_collection(d: Path, inst_name: str, inst: T.Instance,
                    max_seeds: int = 99) -> dict:
    runs = {}
    for seed in range(1, max_seeds + 1):
        p = d / f"seed{seed}.tour"
        if not p.exists():
            continue
        tour = T.read_lkh_tour(p, inst.n)
        runs[seed] = (tour, inst.tour_length(tour), edges_of(tour))
    return runs


def pairwise_stats(runs: dict) -> dict:
    ks = sorted(runs)
    common, sym, jac = [], [], []
    for i in range(len(ks)):
        for j in range(i + 1, len(ks)):
            a = runs[ks[i]][2]
            b = runs[ks[j]][2]
            inter = len(a & b)
            uni = len(a | b)
            common.append(inter)
            sym.append(len(a ^ b))
            jac.append(inter / uni)
    return {"n_pairs": len(common),
            "common_mean": float(np.mean(common)),
            "symdiff_mean": float(np.mean(sym)),
            "symdiff_sd": float(np.std(sym, ddof=1)) if len(sym) > 1 else 0.0,
            "symdiff_min": int(np.min(sym)), "symdiff_max": int(np.max(sym)),
            "jaccard_mean": float(np.mean(jac)),
            "jaccard_min": float(np.min(jac)),
            "_pairs": list(zip(common, sym, jac))}


def backbone_sets(runs: dict) -> dict:
    ks = sorted(runs)
    sets = [runs[k][2] for k in ks]
    union = set().union(*sets)
    inter = set(sets[0])
    for s in sets[1:]:
        inter &= s
    half = len(ks) / 2.0
    freq = {}
    for s in sets:
        for e in s:
            freq[e] = freq.get(e, 0) + 1
    halfset = {e for e, c in freq.items() if c > half}
    return {"n_runs": len(ks), "n_edges": len(sets[0]),
            "union_size": len(union), "all_size": len(inter),
            "half_size": len(halfset),
            "all_frac": len(inter) / len(sets[0]),
            "half_frac": len(halfset) / len(sets[0]),
            "_freq": freq, "_all": inter, "_half": halfset}


def consensus_disagreement(runs: dict, k: int, max_splits: int = 200,
                           rng: np.random.Generator | None = None) -> dict | None:
    """Build two disjoint k-run majority consensuses, measure |A^B|."""
    import itertools
    ks = sorted(runs)
    n = len(ks)
    if n < 2 * k:
        return None
    rng = rng or np.random.default_rng(0)
    splits = []
    for comb in itertools.combinations(ks, k):
        rest = [x for x in ks if x not in comb]
        if len(rest) < k:
            continue
        # pair comb with a deterministic disjoint group (first k of rest)
        splits.append((comb, tuple(rest[:k])))
    # de-duplicate mirrored splits
    seen = set()
    uniq = []
    for a, b in splits:
        key = tuple(sorted([tuple(a), tuple(b)]))
        if key in seen:
            continue
        seen.add(key)
        uniq.append((a, b))
    if len(uniq) > max_splits:
        idx = rng.choice(len(uniq), size=max_splits, replace=False)
        uniq = [uniq[i] for i in idx]
    ds, js, comm = [], [], []
    for a, b in uniq:
        sa = _consensus_majority([runs[x][2] for x in a])
        sb = _consensus_majority([runs[x][2] for x in b])
        inter = len(sa & sb)
        ds.append(len(sa ^ sb))
        js.append(inter / len(sa | sb) if sa | sb else 1.0)
        comm.append(inter)
    return {"k": k, "n_splits": len(uniq),
            "symdiff_mean": float(np.mean(ds)),
            "symdiff_sd": float(np.std(ds, ddof=1)) if len(ds) > 1 else 0.0,
            "symdiff_min": int(np.min(ds)), "symdiff_max": int(np.max(ds)),
            "jaccard_mean": float(np.mean(js)),
            "common_mean": float(np.mean(comm)),
            "_sym": ds, "_jac": js}


def _consensus_majority(sets: list[frozenset]) -> set:
    freq: dict = {}
    for s in sets:
        for e in s:
            freq[e] = freq.get(e, 0) + 1
    half = len(sets) / 2.0
    return {e for e, c in freq.items() if c > half}


def stability_features(inst_name: str, runs: dict, bb: dict,
                       edge_csv: Path | None) -> dict | None:
    """Correlate per-edge stability with geometric features (best-tour edges)."""
    if edge_csv is None or not edge_csv.exists():
        return None
    rows = list(csv.DictReader(open(edge_csv)))
    freq = bb["_freq"]
    n_runs = bb["n_runs"]
    stab, feats = [], {k: [] for k in ("d", "d_over_minnn1", "max_rank",
                                       "cand_dt", "gabriel", "rng",
                                       "cand_alpha5", "cand_quad5", "cand_nn5")}
    for r in rows:
        e = (min(int(r["u"]), int(r["v"])), max(int(r["u"]), int(r["v"])))
        stab.append(freq.get(e, 0) / n_runs)
        feats["d"].append(float(r["d"]))
        feats["d_over_minnn1"].append(float(r["d_over_minnn1"]))
        feats["max_rank"].append(float(r["max_rank"]))
        for k in ("cand_dt", "gabriel", "rng", "cand_alpha5", "cand_quad5",
                  "cand_nn5"):
            if k in r:
                feats[k].append(float(r[k]))
    stab = np.asarray(stab)
    out = {"n_edges": len(stab), "mean_stability": float(stab.mean()),
           "frac_all_runs": float((stab == 1.0).mean()),
           "frac_absent": float((stab == 0.0).mean()),
           "spearman": {}}
    for k, v in feats.items():
        if len(v) == len(stab):
            out["spearman"][k] = round(G.spearman(np.asarray(v), stab), 4)
    out["mean_stability_by_dt"] = {
        "dt": float(stab[np.asarray(feats["cand_dt"]) == 1].mean()),
        "non_dt": (float(stab[np.asarray(feats["cand_dt"]) == 0].mean())
                   if (np.asarray(feats["cand_dt"]) == 0).any() else None)}
    return out


def analyse_collection(name: str, coll_dir: Path, inst: T.Instance,
                       edge_csv: Path | None, max_seeds: int = 99) -> dict | None:
    runs = load_collection(coll_dir, name, inst, max_seeds)
    if len(runs) < 2:
        return None
    pw = pairwise_stats(runs)
    bb = backbone_sets(runs)
    costs = [runs[k][1] for k in sorted(runs)]
    out = {"inst": name, "n": inst.n, "n_runs": len(runs),
           "cost_min": int(min(costs)), "cost_max": int(max(costs)),
           "cost_spread_pct": 100.0 * (max(costs) - min(costs)) / min(costs),
           "pairwise": {k: v for k, v in pw.items() if not k.startswith("_")},
           "backbone": {k: v for k, v in bb.items() if not k.startswith("_")},
           "consensus": {}}
    if inst.optimum:
        out["optimum"] = inst.optimum
        out["gap_pct"] = 100.0 * (min(costs) - inst.optimum) / inst.optimum
    rng = np.random.default_rng(42)
    for k in (2, 3, 4):
        c = consensus_disagreement(runs, k, rng=rng)
        if c:
            out["consensus"][str(k)] = {kk: vv for kk, vv in c.items()
                                        if not kk.startswith("_")}
            out["consensus"][str(k)]["frac_of_n"] = c["symdiff_mean"] / inst.n
    sf = stability_features(name, runs, bb, edge_csv)
    if sf:
        out["stability"] = sf
    # bootstrap CI of mean pairwise symdiff
    pairs = np.array([p[1] for p in pw["_pairs"]], dtype=float)
    rngb = np.random.default_rng(7)
    boots = [pairs[rngb.integers(0, len(pairs), len(pairs))].mean()
             for _ in range(1000)]
    out["symdiff_ci95"] = [float(np.quantile(boots, 0.025)),
                           float(np.quantile(boots, 0.975))]
    return out


def fit_scaling(points: list[dict]) -> dict:
    """log(mean symdiff) = log c + alpha log n ; bootstrap over instances."""
    pts = [(p["n"], p["pairwise"]["symdiff_mean"]) for p in points
           if p["pairwise"]["symdiff_mean"] > 0]
    if len(pts) < 3:
        return {"n_points": len(pts), "alpha": None}
    n = np.log([p[0] for p in pts])
    d = np.log([p[1] for p in pts])
    A_ = np.vstack([np.ones_like(n), n]).T
    coef, *_ = np.linalg.lstsq(A_, d, rcond=None)
    pred = A_ @ coef
    ss_res = ((d - pred) ** 2).sum()
    ss_tot = ((d - d.mean()) ** 2).sum()
    r2 = 1 - ss_res / ss_tot if ss_tot > 0 else 0.0
    rng = np.random.default_rng(11)
    alphas = []
    for _ in range(2000):
        idx = rng.integers(0, len(pts), len(pts))
        if len(set(idx.tolist())) < 2:
            continue
        c2, *_ = np.linalg.lstsq(A_[idx], d[idx], rcond=None)
        alphas.append(c2[1])
    return {"n_points": len(pts),
            "alpha": float(coef[1]), "log_c": float(coef[0]),
            "c": float(np.exp(coef[0])), "r2": float(r2),
            "alpha_ci95": [float(np.quantile(alphas, 0.025)),
                           float(np.quantile(alphas, 0.975))],
            "points": [{"n": int(p[0]), "mean_symdiff": float(p[1])}
                       for p in pts]}


def collect(collections: dict[str, tuple[Path, int]]) -> dict:
    """collections: name -> (tour_dir, max_seeds)."""
    out = {}
    for name, (d, max_seeds) in collections.items():
        if not d.exists():
            print(f"skip {name}: no tours")
            continue
        # discover instance file
        if name in T.DEV:
            inst = T.parse_instance(name)
        else:
            base = name.split("__")[0]
            p = T.WORK / "synth" / f"{base}.tsp"
            if not p.exists():
                continue
            inst = T.parse_instance(name, p)
        edge_csv = T.WORK / "edges" / f"{name}.csv"
        r = analyse_collection(name, d, inst, edge_csv, max_seeds)
        if r is None:
            continue
        out[name] = r
        pw = r["pairwise"]
        print(f"{name:22s} n={r['n']:5d} runs={r['n_runs']} "
              f"spread={r['cost_spread_pct']:.3f}% "
              f"symdiff={pw['symdiff_mean']:.1f} "
              f"CI={[round(x,1) for x in r['symdiff_ci95']]} "
              f"J={pw['jaccard_mean']:.4f} "
              f"bb_all={r['backbone']['all_frac']:.3f} "
              f"bb_half={r['backbone']['half_frac']:.3f}", flush=True)
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", default="all", choices=("dev", "synth", "all",
                                                     "configs"))
    a = ap.parse_args()
    colls: dict[str, tuple[Path, int]] = {}
    if a.set in ("dev", "all"):
        for name in T.DEV:
            colls[name] = (A.TOURS / name, A.NSEEDS[name])
    if a.set in ("synth", "all"):
        for name in ("su1500", "su2000", "su3000", "su4000",
                     "sc2000", "sc4000", "xg400", "xg1024", "xg2500", "jg1024"):
            colls[name] = (T.WORK / "synth_tours" / name, 6)
    if a.set in ("configs", "all"):
        for name in ("xg1024", "xg2500"):
            for cfg in ("quad5", "nn5", "delaunay"):
                colls[f"{name}__{cfg}"] = (T.WORK / "synth_tours" /
                                           f"{name}__{cfg}", 4)
    out = collect(colls)
    tag = a.set
    p = T.WORK / f"backbone_{tag}.json"
    p.write_text(json.dumps(out, indent=1))
    # scaling fits
    uni = [out[k] for k in out if k.startswith(("u1k", "u5k", "su"))]
    grid = [out[k] for k in out if k.startswith(("g1k", "xg", "jg"))]
    clus = [out[k] for k in out if k.startswith(("c1k", "c5k", "sc"))]
    fits = {"uniform": fit_scaling(uni), "grid": fit_scaling(grid),
            "clustered": fit_scaling(clus), "all": fit_scaling(list(out.values()))}
    (T.WORK / f"backbone_{tag}_scaling.json").write_text(json.dumps(fits, indent=1))
    print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk != "points"}
                      for k, v in fits.items()}, indent=1))
    print(f"wrote {p}")


if __name__ == "__main__":
    main()
