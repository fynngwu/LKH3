"""R3 (struct-stats): edge rank / geometry laws of near-optimal tours.

For each dev instance:
  * take the verified best tour among independently seeded LKH runs,
  * annotate every tour edge with: integer length, k-NN rank in both directions,
    tie counts, Delaunay / Gabriel / RNG / beta=1.5 skeleton membership,
    membership in LKH-3 candidate sets (alpha-5/10, quadrant-5/10, NN-5),
  * compute random-pair baselines for the same predicates,
  * write per-edge tables to /tmp/r3/edges/<inst>.csv and a summary JSON.

Run:  .venv/bin/python edge_laws.py [--inst u1k ...]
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

EDGES = T.WORK / "edges"
FAMILY = {"eil101": "tsplib", "pr1002": "tsplib", "pr2392": "tsplib",
          "pcb3038": "tsplib", "fnl4461": "tsplib",
          "u1k": "uniform", "u5k": "uniform",
          "c1k": "clustered", "c5k": "clustered", "g1k": "grid"}


def best_tour(inst: T.Instance) -> tuple[list[int], int, int]:
    best, best_cost, best_seed = None, None, None
    for seed in range(1, A.NSEEDS[inst.name] + 1):
        p = A.TOURS / inst.name / f"seed{seed}.tour"
        if not p.exists():
            continue
        tour = T.read_lkh_tour(p, inst.n)
        cost = inst.tour_length(tour)
        if best_cost is None or cost < best_cost:
            best, best_cost, best_seed = tour, cost, seed
    assert best is not None, f"no tours for {inst.name}"
    return best, best_cost, best_seed


def load_cand_bundle(inst_name: str) -> dict:
    """Return {name: (undirected_set, dict)} plus 'dt' as undirected set."""
    bundle = {"dt": (set(map(tuple, np.sort(
        G.load_delaunay(A.DUMP / f"{inst_name}.dt"), axis=1))), None)}
    for var in A.VARIANTS:
        if var == "dt":
            continue
        p = A.DUMP / f"{inst_name}.{var}"
        if p.exists():
            cd = G.load_candidates(p)
            bundle[var] = (G.undirected_edge_set(cd), cd)
    return bundle


def edge_table(inst: T.Instance, tour: list[int], seed: int) -> list[dict]:
    n = inst.n
    ed = inst.tour_edges(tour)
    edges = np.array([(u, v) for u, v, _ in ed], dtype=np.int64)
    P = inst.coords
    de = np.hypot(P[edges[:, 0], 0] - P[edges[:, 1], 0],
                  P[edges[:, 0], 1] - P[edges[:, 1], 1])

    bundle = load_cand_bundle(inst.name)
    sk = G.skeleton_membership(inst, edges, betas=(1.0, 1.5, 2.0))
    kn = G.knn_ranks(inst, edges)

    rows = []
    for k, (u, v, d) in enumerate(ed):
        row = {"inst": inst.name, "family": FAMILY[inst.name], "n": n,
               "u": int(u), "v": int(v), "d": int(d),
               "d_euclid": round(float(de[k]), 6),
               "rank_uv": int(kn["rank_uv"][k]), "rank_vu": int(kn["rank_vu"][k]),
               "min_rank": int(min(kn["rank_uv"][k], kn["rank_vu"][k])),
               "max_rank": int(max(kn["rank_uv"][k], kn["rank_vu"][k])),
               "tie_uv": int(kn["tie_uv"][k]), "tie_vu": int(kn["tie_vu"][k]),
               "nn1_u": int(kn["nn1"][u]), "nn1_v": int(kn["nn1"][v]),
               "d_over_minnn1": round(float(d) / max(1, min(kn["nn1"][u], kn["nn1"][v])), 6),
               "d_over_maxnn1": round(float(d) / max(1, max(kn["nn1"][u], kn["nn1"][v])), 6),
               "gabriel": int(sk[1.0][k]), "beta15": int(sk[1.5][k]),
               "rng": int(sk[2.0][k])}
        for name, (eset, cd) in bundle.items():
            if name == "dt":
                row["cand_dt"] = int((u, v) in eset or (v, u) in eset)
            else:
                row[f"cand_{name}"] = int((u, v) in eset or (v, u) in eset)
                dirflag = 0
                if cd is not None:
                    dirflag = int(any(x == v for x, _ in cd.get(u, [])) or
                                  any(x == u for x, _ in cd.get(v, [])))
                row[f"cdir_{name}"] = dirflag
        rows.append(row)
    return rows


def rand_pairs(n: int, n_sample: int) -> np.ndarray:
    rng = np.random.default_rng(12345)
    seen = set()
    pairs = []
    while len(pairs) < n_sample:
        u, v = (int(x) for x in rng.choice(n, 2, replace=False))
        if u > v:
            u, v = v, u
        if (u, v) in seen:
            continue
        seen.add((u, v))
        pairs.append((u, v))
    return np.array(pairs, dtype=np.int64)


def random_pair_rows(inst: T.Instance, n_sample: int = 3000) -> list[dict]:
    n = inst.n
    edges = rand_pairs(n, min(n_sample, n * (n - 1) // 2))
    bundle = load_cand_bundle(inst.name)
    sk = G.skeleton_membership(inst, edges, betas=(1.0, 1.5, 2.0))
    rows = []
    for k, (u, v) in enumerate(edges):
        row = {"inst": inst.name, "family": FAMILY[inst.name], "n": n,
               "u": int(u), "v": int(v),
               "d": int(inst.pair_int(int(u), int(v))),
               "gabriel": int(sk[1.0][k]), "beta15": int(sk[1.5][k]),
               "rng": int(sk[2.0][k])}
        for name, (eset, _cd) in bundle.items():
            row[f"cand_{name}"] = int((u, v) in eset or (v, u) in eset)
        rows.append(row)
    return rows


def summarize(inst_name: str, rows: list[dict], base: list[dict]) -> dict:
    n = rows[0]["n"]
    cand_names = [k[5:] for k in rows[0] if k.startswith("cand_")]
    out = {"inst": inst_name, "family": FAMILY[inst_name], "n": n,
           "n_tour_edges": len(rows),
           "dt_frac": float(np.mean([r["cand_dt"] for r in rows])),
           "gabriel_frac": float(np.mean([r["gabriel"] for r in rows])),
           "beta15_frac": float(np.mean([r["beta15"] for r in rows])),
           "rng_frac": float(np.mean([r["rng"] for r in rows])),
           "min_rank_le": {str(k): float(np.mean([r["min_rank"] <= k for r in rows]))
                           for k in (0, 1, 2, 3, 5, 10)},
           "max_rank_le": {str(k): float(np.mean([r["max_rank"] <= k for r in rows]))
                           for k in (0, 1, 2, 3, 5, 10, 20)},
           "mean_min_rank": float(np.mean([r["min_rank"] for r in rows])),
           "mean_max_rank": float(np.mean([r["max_rank"] for r in rows])),
           "max_max_rank": int(max(r["max_rank"] for r in rows)),
           "n_non_dt": int(sum(1 for r in rows if not r["cand_dt"])),
           "non_dt_edges": [{"u": r["u"], "v": r["v"], "d": r["d"],
                             "min_rank": r["min_rank"], "max_rank": r["max_rank"],
                             "rng": r["rng"]}
                            for r in rows if not r["cand_dt"]][:20],
           "cand_frac": {k: float(np.mean([r[f"cand_{k}"] for r in rows]))
                         for k in cand_names},
           "cdir_frac": {k[5:]: float(np.mean([r[k] for r in rows]))
                         for k in rows[0] if k.startswith("cdir_")},
           "base": {
               "dt_frac": float(np.mean([r["cand_dt"] for r in base])),
               "gabriel_frac": float(np.mean([r["gabriel"] for r in base])),
               "beta15_frac": float(np.mean([r["beta15"] for r in base])),
               "rng_frac": float(np.mean([r["rng"] for r in base])),
               "cand_frac": {k: float(np.mean([r[f"cand_{k}"] for r in base]))
                             for k in cand_names},
           },
           "d_over_minnn1_quantiles": {
               str(q): float(np.quantile([r["d_over_minnn1"] for r in rows], q))
               for q in (0.0, 0.25, 0.5, 0.75, 0.95, 1.0)},
           "tie_frac": float(np.mean([(r["tie_uv"] + r["tie_vu"]) > 0 for r in rows])),
           "tie_frac_maxrank0": float(np.mean(
               [(r["tie_uv"] + r["tie_vu"]) > 0 for r in rows if r["max_rank"] == 0])),
           }
    # union coverages of candidate sets (tour edges)
    def union_frac(names):
        names = [nm for nm in names if nm == "dt" or nm in cand_names]
        vals = []
        for r in rows:
            ok = False
            for nm in names:
                if nm == "dt":
                    ok = ok or bool(r["cand_dt"])
                else:
                    ok = ok or bool(r[f"cand_{nm}"])
            vals.append(ok)
        return float(np.mean(vals)) if vals else float("nan")
    out["union_frac"] = {
        "dt+quad5": union_frac(["dt", "quad5"]),
        "dt+nn5": union_frac(["dt", "nn5"]),
        "quad5+nn5": union_frac(["quad5", "nn5"]),
        "dt+quad5+nn5": union_frac(["dt", "quad5", "nn5"]),
        "dt+alpha5": union_frac(["dt", "alpha5"]),
    }
    return out


def run_one(inst_name: str) -> dict:
    inst = T.parse_instance(inst_name)
    tour, cost, seed = best_tour(inst)
    rows = edge_table(inst, tour, seed)
    base = random_pair_rows(inst)
    EDGES.mkdir(parents=True, exist_ok=True)
    with open(EDGES / f"{inst_name}.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    with open(EDGES / f"{inst_name}.random.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(base[0].keys()))
        w.writeheader()
        w.writerows(base)
    s = summarize(inst_name, rows, base)
    s["tour_cost"] = cost
    s["tour_seed"] = seed
    s["optimum"] = inst.optimum
    s["gap_pct"] = (None if not inst.optimum else
                    100.0 * (cost - inst.optimum) / inst.optimum)
    return s


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--inst", nargs="*", default=list(T.DEV))
    a = ap.parse_args()
    out = {}
    for name in a.inst:
        if not (A.DUMP / f"{name}.dt").exists():
            print(f"skip {name}: no dump yet", flush=True)
            continue
        s = run_one(name)
        out[name] = s
        print(f"{name:9s} n={s['n']:5d} cost={s['tour_cost']} gap={s['gap_pct']} "
              f"DT={s['dt_frac']:.4f} Gab={s['gabriel_frac']:.4f} "
              f"RNG={s['rng_frac']:.4f} nonDT={s['n_non_dt']} "
              f"quad5={s['cand_frac'].get('quad5')} "
              f"alpha5={s['cand_frac'].get('alpha5')}", flush=True)
    p = T.WORK / "edge_summary.json"
    old = json.loads(p.read_text()) if p.exists() else {}
    old.update(out)
    p.write_text(json.dumps(old, indent=1))
    print(f"wrote {p}")


if __name__ == "__main__":
    main()
