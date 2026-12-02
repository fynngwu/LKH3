"""DU probe: ALPHA vs DIST-ordered candidates at equal wall budget (Lead's home-run
manifest, restricted to 2 instances x 2 budgets x 1 seed for a first look).

NOT a published benchmark: single seed, shared host, no interleaving.
"""
import json, subprocess, sys, time
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT / "tsp" / "routes" / "r4_du" / "data"
BIN = ROOT / "vendor" / "builds" / "r4-src" / "LKH"
OUT = DATA / "raw" / "probe"
OUT.mkdir(parents=True, exist_ok=True)

def run_cell(inst, budget, seed, arm, k=8):
    tag = f"{arm}"
    d = OUT / inst / f"{budget}s_s{seed}_{tag}"
    d.mkdir(parents=True, exist_ok=True)
    lines = [f"PROBLEM_FILE = {ROOT/'data/raw/tsplib/instances'/f'{inst}.tsp'}",
             "RUNS = 1", f"SEED = {seed}", f"TIME_LIMIT = {budget}",
             "TRACE_LEVEL = 1", f"MAX_CANDIDATES = {k}",
             f"R4_TRIAL_FILE = {d/'trials.csv'}",
             f"OUTPUT_TOUR_FILE = {d/'tour.tsp'}"]
    if arm == "dist":
        lines.append(f"R4_CAND_ORDER = {DATA/'raw'/f'dump_{inst}_k{k}'/'order_dist.txt'}")
    elif arm == "quad":
        lines.append("CANDIDATE_SET_TYPE = QUADRANT")
    (d / "run.par").write_text("\n".join(lines) + "\n")
    t0 = time.time()
    r = subprocess.run(["taskset", "-c", "19", str(BIN), str(d / "run.par")],
                       capture_output=True, text=True, timeout=budget + 60)
    wall = time.time() - t0
    best = None
    tr = d / "trials.csv"
    if tr.exists():
        rows = [l.split(",") for l in tr.read_text().strip().split("\n")[1:] if l.strip()]
        costs = [(float(x[1]), int(x[2].split(".")[0]) if "." in x[2] else int(x[2])) for x in rows]
        # LKH prints raw cost in Precision units on the trial line; take the
        # running best <= budget
        within = [c for (t, c) in costs if t <= budget]
        if within:
            best = min(within)
    meta = {"inst": inst, "budget": budget, "seed": seed, "arm": arm, "wall": wall,
            "best_at_budget": best, "log_tail": (r.stdout + r.stderr)[-400:]}
    (d / "meta.json").write_text(json.dumps(meta, indent=1))
    return meta

def main():
    cells = [("d1291", 2), ("d1291", 10), ("fl1400", 2), ("fl1400", 10)]
    res = []
    for inst, budget in cells:
        for arm in ("alpha", "dist", "quad"):
            m = run_cell(inst, budget, 1, arm)
            res.append(m)
            print(inst, budget, arm, m["best_at_budget"], round(m["wall"], 2), flush=True)
    (DATA / "probe_du_cells.json").write_text(json.dumps(res, indent=1))

if __name__ == "__main__":
    main()
