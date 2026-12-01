#!/usr/bin/env python3
"""M-E / EXT1-03 item 3: rank optimal-tour edges with the REAL LKH alpha.

Scores per edge e = (a,b), all oriented so that a HIGHER score = "more likely in
the optimal tour":

  alpha_LKH  : -alpha(e) from LKH's own final candidate pass (dumped)
  gamma_MST  : -gamma(e), the MST forcing sensitivity of L-ME-001 computed on
               the SAME 1-tree LKH used (so alpha vs gamma is a pure formula
               difference, not a different pi/tree)
  delta_1tree: -Delta(e), the forced-1-tree gain (me_experiments.forcing_gain_rooted)
  redcost    : -r(e) = -(c + pi_a + pi_b)
  length     : -c(e)

AUC = P(score_opt > score_non) + 0.5 P(=), ties counted at 1/2 (exactly the
me_experiments.auc convention, so numbers are comparable with block 1).

  taskset -c 9 .venv/bin/python tsp/routes/r6_dual/me_auc_real.py [NAME...]
"""
from __future__ import annotations
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tsp"))
import me_lkhalpha as ML
import me_dual as MD
import me_experiments as ME

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "tsp" / "runs" / "r6dual" / "me"


def auc(scores, labels):
    pos = np.array([scores[e] for e in labels], float)
    neg = np.array([scores[e] for e in scores if e not in labels], float)
    if not len(pos) or not len(neg):
        return None
    return float((pos[:, None] > neg[None, :]).mean()
                 + 0.5 * (pos[:, None] == neg[None, :]).mean())


def spearman(x, y):
    rx = np.argsort(np.argsort(x)).astype(float)
    ry = np.argsort(np.argsort(y)).astype(float)
    return float(np.corrcoef(rx, ry)[0, 1])


def published_opt(name):
    d = json.loads((ROOT / "data" / "raw" / "tsplib" / "published_optima.json").read_text())
    v = d["values"][name]
    return v.get("_plain", v) if isinstance(v, dict) else v


def reference_tour(name, inst):
    import re
    p = ROOT / "data" / "raw" / "tsplib" / "tours" / f"{name}.tour"
    txt = p.read_text()
    m = re.search(r"TOUR_SECTION(.*?)(?:-\s*1\s*)?(?:EOF|$)", txt, re.S)
    return [int(x) for x in m.group(1).split()]


def one(name: str):
    inst, n = ML.load(name)
    D1 = ML.dense_D(inst, n)                     # 1-based
    r = ML.run_lkh(name)
    trees, (heads, edges, final) = r["tree"], r["alpha"]
    gcall = max(c for c, h in heads.items() if h["maxcand"] > 0)
    t = trees[heads[gcall]["tree"]]
    first = t["first"]
    pi = np.array([0] + [t["nodes"][i][2] for i in range(1, n + 1)], float)
    D0 = D1[1:, 1:].astype(float)                 # 0-based for me_dual
    pi0 = pi[1:]
    e = edges[gcall]
    alpha = {}
    gamma = {}
    for (a, b), (be, d, al) in e.items():
        alpha[(a, b)] = al
        if a != first and b != first:
            gamma[(a, b)] = d - be
    # optimal edge set: exact Held-Karp when n is small enough, else a
    # reference optimal tour from data/raw/tsplib/tours (verified against the
    # published optimum).  NB: with a reference tour the label set is THAT
    # tour's edges, not the union over all optimal tours (EXT1-04's (c)).
    tour = reference_tour(name, inst)
    assert inst.tour_length(tour) == published_opt(name), \
        f"{name}: reference tour is not optimal"
    opt = inst.tour_length(tour)
    # TSPLIB .tour files are 1-based; our edge keys are 1-based too
    opt_edges = {tuple(sorted(e)) for e in
                 zip(tour, tour[1:] + tour[:1])}
    R = D1 + pi[:, None] + pi[None, :]
    allp = [(a, b) for a in range(1, n + 1) for b in range(a + 1, n + 1)]
    # Delta must use its OWN rooted dual: LKH's pi is a 1-tree (unrooted)
    # dual and the rooted formulas of me_experiments do not apply to it.
    pi_r, _, _, _, _ = ME.subgradient_ascent(D0, float(opt), max_iter=3000)
    pi0 = pi_r
    d0, _ = ME.forcing_gain_rooted(D0, pi0, 0,
                                   [(a - 1, b - 1) for a, b in allp])
    deltas = {(a + 1, b + 1): v for (a, b), v in d0.items()}

    def build(fn):
        out = {}
        for p in allp:
            v = fn(p)
            if v is not None:
                out[p] = v
        return out

    S = {
        "alpha_LKH": build(lambda p: -alpha[p] if p in alpha else None),
        # gamma is undefined on the O(n) leaf star; there LKH's own value is
        # used (flagged separately) so every score covers the same edge set
        "gamma_MST": build(lambda p: -gamma[p] if p in gamma else
                           (-alpha[p] if p in alpha else None)),
        "delta_1tree": build(lambda p: -float(deltas[p])),
        "redcost": build(lambda p: -float(R[p])),
        "length": build(lambda p: -float(D1[p])),
    }
    # alpha vs gamma where both defined
    keys = [p for p in allp if p in alpha and p in gamma]
    x = np.array([alpha[k] for k in keys], float)
    y = np.array([gamma[k] for k in keys], float)
    res = dict(instance=name, n=n, opt=opt, LB=t["Sum"] / 100.0,
               n_pairs=len(allp), n_alpha_vs_gamma=len(keys),
               alpha_eq_gamma=int((x == y).sum()),
               spearman_alpha_gamma=spearman(x, y),
               n_adjacent_leaf_pairs=n - 1,
               auc={k: auc({p: v for p, v in S[k].items()}, opt_edges)
                    for k in S})
    # optimal edges under alpha>0 (the X-ME-001 naive rule) using the REAL alpha
    res["opt_edges_missing_alpha"] = sum(1 for p in opt_edges if p not in alpha)
    res["opt_edges_with_alpha_pos"] = sum(
        1 for p in opt_edges if alpha.get(p, 0) > 0)
    res["opt_edges_with_gamma_pos"] = sum(
        1 for p in opt_edges if gamma.get(p, 0) > 0)
    return res


def main():
    names = sys.argv[1:] or ["berlin52", "eil51"]
    rows = [one(nm) for nm in names]
    for r in rows:
        print(json.dumps({k: r[k] for k in
                          ("instance", "n", "opt", "LB", "alpha_eq_gamma",
                           "n_alpha_vs_gamma", "spearman_alpha_gamma",
                           "opt_edges_with_alpha_pos", "opt_edges_with_gamma_pos")}))
        print("   AUC", json.dumps({k: round(v, 4) if v else v
                                    for k, v in r["auc"].items()}))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "auc_real.json").write_text(json.dumps(rows, indent=1))


if __name__ == "__main__":
    main()
