"""Route R4-AT benchmark driver: run LKH component configurations on frozen cells.

Serial, one process at a time. Designs are *interleaved*: within one instance and
seed, all configurations of the design are executed in a fixed pseudo-random
order, so that host drift hits every configuration in expectation equally.

Every cell records: anytime cost at the budget (from the R4 trial trace), the
verified final tour cost, wall time, load average, binary digest.
"""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from tsp.harness import parse_tsplib, read_tour, check_tour  # noqa: E402

LKH = ROOT / "vendor" / "builds" / "r4-src" / "LKH"
INST = ROOT / "data" / "raw" / "tsplib" / "instances"
DATA = Path(__file__).resolve().parent / "data"


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def anytime_cost(trials_csv: Path, budget: float):
    """Best trial cost with time_s <= budget; None if no trial finished in time."""
    if not trials_csv.exists():
        return None, 0
    best, ntrial = None, 0
    for line in trials_csv.read_text().splitlines()[1:]:
        f = line.split(",")
        if len(f) < 3:
            continue
        t, c = float(f[1]), int(f[2])
        ntrial += 1
        if t <= budget and (best is None or c < best):
            best = c
    return best, ntrial


def run_cell(inst: str, budget: float, seed: int, params: dict, outdir: Path,
             tag: str) -> dict:
    d = outdir / f"{tag}__{inst}__b{budget:g}__s{seed}"
    d.mkdir(parents=True, exist_ok=True)
    tsp = INST / f"{inst}.tsp"
    par = d / "run.par"
    p = {
        "PROBLEM_FILE": str(tsp),
        "OUTPUT_TOUR_FILE": str(d / "tour.tsp"),
        "RUNS": 1,
        "SEED": seed,
        "TIME_LIMIT": f"{budget:g}",
        "TRACE_LEVEL": 1,
        "R4_TRIAL_FILE": str(d / "trials.csv"),
    }
    p.update(params)
    par.write_text("\n".join(f"{k} = {v}" for k, v in p.items()) + "\n")
    load0 = os.getloadavg()
    t0 = time.time()
    with open(d / "solver.log", "w") as log:
        rc = subprocess.call([str(LKH), str(par.resolve())], stdout=log,
                             stderr=subprocess.STDOUT, cwd=d)
    wall = time.time() - t0
    load1 = os.getloadavg()
    cat, ntr = anytime_cost(d / "trials.csv", budget)
    final = None
    if (d / "tour.tsp").exists():
        try:
            tour = read_tour(d / "tour.tsp")
            ok, length, _ = check_tour(parse_tsplib(tsp), tour)
            if ok:
                final = length
        except Exception:
            final = None
    rec = {"tag": tag, "instance": inst, "budget": budget, "seed": seed,
           "params": params, "rc": rc, "wall_s": round(wall, 3),
           "cost_at_budget": cat, "n_trials": ntr, "final_cost": final,
           "load0": round(load0[0], 2), "load1": round(load1[0], 2),
           "t_start": time.strftime("%Y-%m-%dT%H:%M:%S")}
    (d / "meta.json").write_text(json.dumps(rec, indent=1))
    return rec


def run_design(cells: list[tuple[str, int]], budget: float,
               configs: list[tuple[str, dict]], outdir: Path,
               order_seed: int = 7) -> list[dict]:
    """configs = [(tag, params)]; cells = [(instance, seed)].

    Interleaved: for each cell, all configs run consecutively in a shuffled
    order (fixed by seed per cell, so the order is reproducible and balanced).
    """
    import random
    outdir.mkdir(parents=True, exist_ok=True)
    rows = []
    meta = {"binary_sha256": sha256(LKH), "budget": budget,
            "n_configs": len(configs), "cells": cells,
            "started": time.strftime("%Y-%m-%dT%H:%M:%S"),
            "load_at_start": os.getloadavg()}
    (outdir / "design.json").write_text(json.dumps(meta, indent=1))
    for inst, seed in cells:
        order = list(configs)
        random.Random(order_seed * 1000 + seed).shuffle(order)
        for tag, params in order:
            rec = run_cell(inst, budget, seed, params, outdir, tag)
            rows.append(rec)
            print(f"{inst:9s} b{budget:<4g} s{seed} {tag:16s} "
                  f"cat={rec['cost_at_budget']} final={rec['final_cost']} "
                  f"ntr={rec['n_trials']:4d} wall={rec['wall_s']:.2f} "
                  f"load={rec['load1']}", flush=True)
    (outdir / "rows.json").write_text(json.dumps(rows, indent=1))
    print(f"[done] {len(rows)} runs in {outdir}")
    return rows


if __name__ == "__main__":
    # calibration: one baseline run at 2 s and one at 10 s
    cells = [("d1291", 1), ("fl1400", 1)]
    for b in (2.0, 10.0):
        run_design(cells, b, [("-", {})], DATA / "calib")
