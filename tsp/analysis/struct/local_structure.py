"""R3 (struct-stats): local optimality structure of near-optimal tours.

For each dev instance and each segment length m in {8,10,12,14}: take length-m
windows of the verified best tour, solve the fixed-endpoint reordering exactly
(segdp), and measure

  * the fraction of windows that are improvable at all,
  * the conditional gain distribution (integer TSPLIB units),
  * the number of tied optimal reorderings (degeneracy indicator),
  * a cheap predictive statistic for improvable windows: the z-scored length of
    the two boundary edges (the tour edges leaving the window) relative to the
    local nearest-neighbour distance.

Outputs /tmp/r3/segments/<inst>.csv and /tmp/r3/local_structure.json.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import acquire as A  # noqa: E402
import graphs as G  # noqa: E402
import segdp  # noqa: E402
import tspio as T  # noqa: E402

SEG = T.WORK / "segments"
MS = (8, 10, 12, 14)
MAX_SEGMENTS = 250


def best_tour(inst_name: str) -> tuple[T.Instance, list[int], int]:
    inst = T.parse_instance(inst_name)
    best, best_cost = None, None
    for seed in range(1, A.NSEEDS[inst_name] + 1):
        p = A.TOURS / inst_name / f"seed{seed}.tour"
        if not p.exists():
            continue
        tour = T.read_lkh_tour(p, inst.n)
        cost = inst.tour_length(tour)
        if best_cost is None or cost < best_cost:
            best, best_cost = tour, cost
    assert best is not None
    return inst, best, best_cost


def nn1_distances(P: np.ndarray, chunk: int = 512) -> np.ndarray:
    n = len(P)
    out = np.empty(n, dtype=np.int64)
    for s in range(0, n, chunk):
        e = min(n, s + chunk)
        Q = P[s:e]
        d = np.hypot(Q[:, None, 0] - P[None, :, 0], Q[:, None, 1] - P[None, :, 1])
        d[np.arange(e - s), np.arange(s, e)] = np.inf
        out[s:e] = np.rint(d.min(axis=1)).astype(np.int64)
    return out


def run_instance(inst_name: str, rng: np.random.Generator) -> tuple[list[dict], dict]:
    inst, tour, cost = best_tour(inst_name)
    n = inst.n
    P = inst.coords
    nn1 = nn1_distances(P)
    D = None
    rows = []
    summ: dict[str, dict] = {}
    for m in MS:
        if m >= n:
            continue
        if n <= 1200:
            starts = list(range(n))
        else:
            starts = sorted(rng.choice(n, size=min(MAX_SEGMENTS, n), replace=False)
                            .tolist())
        segs = [[tour[(i + j) % n] for j in range(m)] for i in starts]
        res = segdp.solve_segments_coords(P, segs)
        for st, seg, r in zip(starts, segs, res):
            a = tour[(st - 1) % n]
            b = tour[st]
            c = tour[(st + m - 1) % n]
            e = tour[(st + m) % n]
            dL = inst.pair_int(a, b)
            dR = inst.pair_int(c, e)
            z = 0.5 * (dL / max(1, min(nn1[a], nn1[b])) +
                       dR / max(1, min(nn1[c], nn1[e])))
            segcost = sum(inst.pair_int(seg[i], seg[i + 1]) for i in range(m - 1))
            nnsum = sum(int(nn1[v]) for v in seg)
            rows.append({"inst": inst_name, "n": n, "m": m, "start": int(st),
                         "cost_tour": cost, "cur": r.cur, "opt": r.opt,
                         "gain": r.gain, "n_opt": r.n_opt,
                         "boundary_z": round(float(z), 6),
                         "segcost_over_nn1sum": round(float(segcost) /
                                                      max(1, nnsum), 6)})
        gains = np.array([r.gain for r in res])
        nopt = np.array([r.n_opt for r in res])
        z = np.array([row["boundary_z"] for row in rows if row["m"] == m])
        improvable = gains > 0
        pos, neg = int(improvable.sum()), int((~improvable).sum())
        summ[str(m)] = {
            "n_segments": len(res),
            "frac_improvable": float(improvable.mean()),
            "n_improvable": pos,
            "mean_gain_cond": float(gains[improvable].mean()) if pos else 0.0,
            "max_gain": int(gains.max()) if len(gains) else 0,
            "sum_gain": int(gains.sum()),
            "gain_quantiles_cond": (
                {str(q): float(np.quantile(gains[improvable], q))
                 for q in (0.5, 0.9, 1.0)} if pos else {}),
            "mean_n_opt": float(nopt.mean()),
            "frac_n_opt_gt1": float((nopt > 1).mean()),
            "auc_boundary_z": (G.auc(z, improvable) if pos >= 20 and neg >= 20
                               else None),
            "spearman_z_gain": (G.spearman(z, gains) if pos >= 20 else None),
        }
    return rows, summ


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--inst", nargs="*", default=list(T.DEV))
    a = ap.parse_args()
    SEG.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(2026)
    out = {}
    for name in a.inst:
        if not (A.TOURS / name).exists() or not any(
                (A.TOURS / name).glob("seed*.tour")):
            print(f"skip {name} (no tours yet)", flush=True)
            continue
        rows, summ = run_instance(name, rng)
        import csv
        with open(SEG / f"{name}.csv", "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)
        out[name] = summ
        line = f"{name:9s} n={len(rows) and rows[0]['n']:5d} "
        for m in MS:
            if str(m) in summ:
                s = summ[str(m)]
                line += (f" | m{m}: imp={s['frac_improvable']:.3f} "
                         f"mg={s['mean_gain_cond']:.1f} "
                         f"nopt={s['frac_n_opt_gt1']:.2f} "
                         f"auc={s['auc_boundary_z']}")
        print(line, flush=True)
    p = T.WORK / "local_structure.json"
    old = json.loads(p.read_text()) if p.exists() else {}
    old.update(out)
    p.write_text(json.dumps(old, indent=1))
    print(f"wrote {p}")


if __name__ == "__main__":
    main()
