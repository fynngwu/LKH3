"""Lead census for Prototype C (route A3): when does an ensemble have diversity?

Route A3's own instrument (`tsp/routes/r7_a3/consensus.py`) did not complete its
selftest inside this round's budget, so the numbers below are produced by this
Lead-owned script from verified LKH tours only.

For each (instance, budget): K seeds -> pairwise symmetric difference, common-edge
fraction, cost spread, and the consensus fragment system at min_frac = 1.0
(edges present in all K tours) with its size histogram and frozen fraction.

Command:  OMP_NUM_THREADS=1 .venv/bin/python -m tsp.routes.r7_a9.consensus_census
"""
import itertools, json, sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
import tsp.harness as H
from tsp.routes.r7_common import tourlib as TL
from tsp.routes.r7_a9 import amso

OUT = ROOT / "tsp" / "runs" / "r7_a9" / "results"
CACHE = ROOT / "tsp" / "runs" / "r7_a9" / "inputs"


def ensemble(inst, budget, seeds, tag):
    tours = []
    for s in seeds:
        p = CACHE / f"{tag}_B{budget:g}_s{s}.tour"
        if not p.exists():
            res = H.run_lkh(Path(inst.path), budget, s, solver="r7_census")
            if res.status == "ok" and res.run_dir:
                src = Path(res.run_dir) / "tour.tsp"
                if src.exists():
                    p.write_text(src.read_text())
        if not p.exists():
            continue
        t = H.read_tour(p)
        ok, c, _ = H.check_tour(inst, t)
        if ok:
            tours.append((c, t))
    return tours


def stats(inst, tours):
    costs = [c for c, _ in tours]
    sd, common = [], []
    for (ca, a), (cb, b) in itertools.combinations(tours, 2):
        ea, eb = TL.edges_of(a), TL.edges_of(b)
        sd.append(100 * len(ea ^ eb) / len(ea))
    inter = set.intersection(*[set(map(tuple, map(sorted, TL.edges_of(t)))) for _, t in tours])
    return {"K": len(tours), "cost_min": min(costs), "cost_max": max(costs),
            "spread_ppm": round(1e6 * (max(costs) - min(costs)) / min(costs), 1),
            "mean_symdiff_pct": round(float(np.mean(sd)), 2) if sd else 0.0,
            "common_edges": len(inter), "common_frac": round(len(inter) / inst.n, 4)}


def main():
    rows = []
    plan = [("eil101", 10.0), ("u1k", 10.0), ("u1k", 2.0), ("u1k", 1.0),
            ("c1k", 10.0), ("c1k", 1.0), ("pr1002", 10.0)]
    for name, B in plan:
        inst = TL.load_instance(name)
        tours = ensemble(inst, B, [1, 2, 3, 4, 5], f"{inst.name}_census")
        if len(tours) < 2:
            print(f"{name} B={B}: {len(tours)} tours, skipped")
            continue
        st = stats(inst, tours)
        best_c, best_t = min(tours)
        frags, n_frozen = amso.cut_frozen_from_tours(best_t, [t for _, t in tours], 1.0)
        sizes = sorted((len(f.nodes) for f in frags), reverse=True)
        st.update({"instance": inst.name, "n": inst.n, "budget": B,
                   "cons_frozen_edges": n_frozen, "cons_m": len(frags),
                   "cons_largest": sizes[0] if sizes else 0,
                   "cons_frozen_length_frac": round(
                       float(TL.internal_costs(inst, frags).sum()) / best_c, 4),
                   "breakeven_speedup": round(len(tours) / 1.0, 1)})
        rows.append(st)
        print(json.dumps(st), flush=True)
    if rows:
        OUT.mkdir(parents=True, exist_ok=True)
        with open(OUT / "consensus_census.csv", "w") as f:
            w = __import__("csv").DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
        lines = ["# Prototype C census — does an ensemble have diversity, and what does consensus freeze?", "",
                 "K = 5 LKH-3.0.6 seeds. `cons_frozen_length_frac` = fraction of the best tour's",
                 "length inside consensus fragments (edges present in all K tours).",
                 "`breakeven_speedup` = K, the factor by which the mechanism must beat one seed",
                 "to pay for building the ensemble at equal end-to-end budget.", "",
                 "| instance | n | B | K | cost min | spread ppm | symdiff % | common edges | consensus m | largest frag | frozen frac |",
                 "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
        for r in rows:
            lines.append(f"| {r['instance']} | {r['n']} | {r['budget']:g} | {r['K']} | {r['cost_min']} | "
                         f"{r['spread_ppm']} | {r['mean_symdiff_pct']} | {r['common_edges']} | "
                         f"{r['cons_m']} | {r['cons_largest']} | {r['cons_frozen_length_frac']} |")
        (OUT / "consensus_census.md").write_text("\n".join(lines) + "\n")
        print(f"wrote {OUT/'consensus_census.md'}")


if __name__ == "__main__":
    main()
