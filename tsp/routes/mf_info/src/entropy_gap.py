#!/usr/bin/env python3
"""M-F step 2 (EXT1-06 iii): marginal edge-occupation proxy vs the true joint
entropy of the solution set, on exhaustive small-n ensembles.

WHAT IS BEING MEASURED
---------------------
Let X be a set of tours on n vertices, |X| = K (all optimal tours, all 2-opt
local optima, or a 2-opt basin), each a uniform binary vector in {0,1}^M over an
edge set E (|E| = M = C(n,2)) with exactly n ones.  D-MF-002 uses the **marginal
proxy**

    H_marg = sum_{e in E} h(p_e),      p_e = P(e in a uniformly random X-member)

whereas the **true joint entropy** of the ensemble is

    H(X) = -sum_{T in X} q_T log q_T,  q_T = 1/|X|  => H = log|X| = log m.

Both are measured in nats.  Two gaps are reported:
  * **additivity gap**  G1 = H_marg - H  (mutual information, >= 0 always)
  * the N_eff conversion N_eff = exp(H_marg/n) vs the number of distinct
    solutions m:  log N_eff = H_marg/n and  log m/n = H/n.

Exhaustive objects (per instance):
  * optimal tours        (all, held-karp DP with multiplicity, n <= 12)
  * 2-opt local optima   (all best-improvement strictly-descending fixed points,
                          n <= 9, via the vectorised engine of M-D `descent.py`)
  * basin ensemble       (all tours whose descent ends in each local optimum)
FAMILIES: uniform / clustered / grid / TSPLIB-like (non-uniform distance from a
low-int coordinate grid) ; geometry is embedded from the n=1000 suite instances
(u1k, c1k, g1k) by subsampling n points, so the small-n ensembles have the same
geometry type as the cells used elsewhere in M-F.

Output: data/entropy_gap.json  (+ printed table).

Usage:  .venv/bin/python tsp/routes/mf_info/src/entropy_gap.py [--reps R] [--ns 7,8,9,10]
"""
from __future__ import annotations

import argparse
import itertools
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[4]
DATA = ROOT / "tsp" / "routes" / "mf_info" / "data"
sys.path.insert(0, str(ROOT / "tsp"))
sys.path.insert(0, str(ROOT / "tsp" / "mathtools"))
sys.path.insert(0, str(ROOT / "tsp" / "routes" / "md_dyn"))
import exact          # noqa: E402  (Held-Karp, exhaustive enumeration)
import descent        # noqa: E402  (vectorised 2-opt exhaustive engine, exact n <= 9)


# ------------------------------------------------------------------ data -----
def load_geometry(name: str) -> np.ndarray:
    p = ROOT / "tsp" / "instances" / "generated" / f"{name}.tsp"
    lines = p.read_text().splitlines()
    i = next(k for k, l in enumerate(lines) if l.strip().startswith("NODE_COORD_SECTION"))
    xy = []
    for l in lines[i + 1:]:
        if l.strip() in ("EOF", ""):
            break
        a = l.split()
        xy.append((float(a[1]), float(a[2])))
    return np.asarray(xy)


FAMILIES = {"uniform_geom": "u1k", "clustered_geom": "c1k", "grid_geom": "g1k",
            "uniform_sq": None}


def instance_xy(family: str, n: int, seed: int, cache: dict) -> np.ndarray:
    rng = np.random.default_rng(seed)
    if FAMILIES[family] is None:                      # plain uniform square
        return rng.random((n, 2))
    src = cache[FAMILIES[family]]
    idx = rng.choice(len(src), size=n, replace=False)
    return src[idx]


def D_of(xy: np.ndarray) -> np.ndarray:
    return np.sqrt(((xy[:, None, :] - xy[None, :, :]) ** 2).sum(-1))


def edge_index(n: int) -> dict:
    return {e: k for k, e in enumerate(itertools.combinations(range(n), 2))}


def tour_mask(tour, eidx: dict) -> np.ndarray:
    m = np.zeros(len(eidx), dtype=np.int8)
    t = list(tour)
    for a, b in zip(t, t[1:] + t[:1]):
        m[eidx[(min(a, b), max(a, b))]] = 1
    return m


# --------------------------------------------------------------- entropy ----
def entropy_stats(masks: np.ndarray, n: int) -> dict:
    """masks: (K, M) 0/1 edge-incidence of K distinct tours."""
    K = len(masks)
    p = masks.mean(axis=0)
    nz = p > 0
    H_marg = float(-(p[nz] * np.log(p[nz])).sum())
    H = math.log(K) if K > 1 else 0.0
    return {"K": int(K), "H_marg": H_marg, "H": H,
            "G1": H_marg - H,
            "N_eff_marg": float(math.exp(H_marg / n)),
            "m": K, "log_m": H,
            "max_cat": float(n * math.log(K)) if K > 1 else 0.0,
            "frac_of_max": float(H_marg / (n * math.log(K))) if K > 1 else 0.0,
            "mean_p_nonzero": float(p[nz].mean()),
            "n_edges_used": int(nz.sum())}


def naive_bias_bound(ens: list[dict]) -> dict:
    """A crude *predictive* bias bound for N_eff when K is what we can afford.

    With K sampled tours the plug-in entropy H_marg(K) is biased DOWN by about
    (d_nz - 1) / (2 K ln 2) (Miller-Madow, in bits -> nats: /(2K)), where d_nz is
    the number of edges with 0 < p < 1.  This bounds |H_marg(K) - H_marg(inf)|
    for the MARGINAL object; it says nothing about G1 = H_marg - log m, which is
    structure, not sampling bias.
    """
    out = {}
    for e in ens:
        d = int((e["K"] > 0) and round(e["n_edges_used"]))
        K = e["K"]
        out[f"K{K}"] = (max(e["n_edges_used"] - e["K"], 0) / (2.0 * K))
    return out


# ----------------------------------------------------------- ensembles ------
def opt_masks(xy, n, eidx, cap=20000) -> np.ndarray | None:
    D = np.rint(D_of(xy) * 1000).astype(np.int64)      # integer metric => exact ties safe
    try:
        tours = exact.enumerate_optimal_tours(D, cap=cap)
    except Exception:
        return None
    if not tours:
        return None
    return np.vstack([tour_mask(t, eidx) for t in tours])


def local_optima_masks(xy, n, eidx) -> tuple[np.ndarray, dict]:
    """All 2-opt local optima (best-improvement, strictly descending) and basins."""
    D = descent.dist_matrix(np.asarray(xy, float))
    states, codes = descent.enumerate_states(n)
    moves = descent.build_moves(n)
    Nidx = descent.neighbour_arrays(states, codes, n, moves)
    cost = descent.tour_costs(states, D)
    flat = states.reshape(-1, n)[Nidx.reshape(-1)].reshape(len(states), len(moves), n)
    Ncost = descent.edge_costs(flat.reshape(-1, n), D).reshape(len(states), len(moves))
    target = descent.descent_map(cost, Ncost, Nidx, "best")
    root = descent.attractor_roots(target)
    atts = np.nonzero(target == np.arange(len(states)))[0]
    masks = np.vstack([tour_mask(states[a], eidx) for a in atts])
    basins = {}
    sizes = np.bincount(root, minlength=len(states))
    for a in atts:
        basins[int(a)] = int(sizes[a])
    return masks, basins


def run(n: int, family: str, seed: int, cache: dict) -> dict:
    xy = instance_xy(family, n, seed, cache)
    eidx = edge_index(n)
    rec = {"n": n, "family": family, "seed": seed}
    om = opt_masks(xy, n, eidx)
    if om is not None:
        rec["optimal"] = entropy_stats(om, n)
        rec["optimal"]["distinct_count_exhaustive"] = int(len(om))
    if n <= 9:
        lo, basins = local_optima_masks(xy, n, eidx)
        rec["local_optima"] = entropy_stats(lo, n)
        rec["local_optima"]["basin_sizes"] = basins
        # the basin ensemble of the biggest basin: all its tours (= one basin)
        D = descent.dist_matrix(np.asarray(xy, float))
        states, codes = descent.enumerate_states(n)
        moves = descent.build_moves(n)
        Nidx = descent.neighbour_arrays(states, codes, n, moves)
        cost = descent.tour_costs(states, D)
        flat = states.reshape(-1, n)[Nidx.reshape(-1)].reshape(len(states), len(moves), n)
        Ncost = descent.edge_costs(flat.reshape(-1, n), D).reshape(len(states), len(moves))
        target = descent.descent_map(cost, Ncost, Nidx, "best")
        root = descent.attractor_roots(target)
        big = int(np.argmax(np.bincount(root, minlength=len(states))))
        mem = np.nonzero(root == big)[0]
        bm = np.vstack([tour_mask(states[i], eidx) for i in mem])
        rec["largest_basin"] = entropy_stats(bm, n)
        rec["largest_basin"]["basin_id"] = big
    return rec


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ns", default="7,8,9,10")
    ap.add_argument("--reps", type=int, default=3)
    ap.add_argument("--out", default=str(DATA / "entropy_gap.json"))
    a = ap.parse_args(argv)
    ns = [int(x) for x in a.ns.split(",")]
    cache = {k: load_geometry(k) for k in ("u1k", "c1k", "g1k")}
    out = {"reps": a.reps, "ns": ns, "records": []}
    for n in ns:
        for family in FAMILIES:
            for r in range(a.reps):
                seed = 1000 * n + 7 * r + hash(family) % 97
                rec = run(n, family, seed, cache)
                out["records"].append(rec)
                o = rec.get("optimal", {})
                lo = rec.get("local_optima", {})
                s = (f"n={n:2d} {family:14s} rep{r}  "
                     f"opt: m={o.get('m', 0):5d} H={o.get('H', 0):7.4f} "
                     f"H_marg={o.get('H_marg', 0):9.3f} (max {o.get('max_cat', 0):.1f}, "
                     f"{100 * o.get('frac_of_max', 0):5.1f}%) N_eff={o.get('N_eff_marg', 0):7.3f}")
                if lo:
                    s += (f" | locopt: m={lo['m']:5d} H={lo['H']:7.4f} H_marg={lo['H_marg']:9.3f} "
                          f"{100 * lo['frac_of_max']:5.1f}% N_eff={lo['N_eff_marg']:7.3f}")
                print(s, flush=True)
    Path(a.out).write_text(json.dumps(out, indent=1))
    print(f"wrote {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
