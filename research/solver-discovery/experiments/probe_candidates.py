#!/usr/bin/env python3
"""Lead probe: candidate-construction type vs anytime quality at short budgets.

Interleaves variants per (instance, budget, seed) cell to cancel host drift.
Writes a JSONL table plus a summary. This is a *dev* exploration, not a
published benchmark: EV owns the official table.
"""
from __future__ import annotations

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
OUT = ROOT / "tsp" / "routes" / "r4_shared" / "cand_probe"

OPT = {"pr1002": 259045, "d1291": 50801, "nrw1379": 56638, "fl1400": 20127,
       "pr2392": 378032, "d1655": 62128}

VARIANTS = {
    "alpha": {"CANDIDATE_SET_TYPE": "ALPHA"},
    "quadrant": {"CANDIDATE_SET_TYPE": "QUADRANT"},
    "delaunay": {"CANDIDATE_SET_TYPE": "DELAUNAY"},
}


def run(inst: str, budget: float, seed: int, name: str, extra: dict) -> dict:
    d = OUT / name / inst / f"{budget:g}s" / f"seed{seed}"
    d.mkdir(parents=True, exist_ok=True)
    par = d / "run.par"
    params = {"PROBLEM_FILE": str(INST / f"{inst}.tsp"),
              "OUTPUT_TOUR_FILE": str(d / "tour.tsp"), "RUNS": 1,
              "SEED": seed, "TIME_LIMIT": f"{budget:g}", "TRACE_LEVEL": 1,
              "R4_TRIAL_FILE": str(d / "trials.csv")}
    params.update(extra)
    par.write_text("\n".join(f"{k} = {v}" for k, v in params.items()) + "\n")
    t0 = time.time()
    with open(d / "log", "w") as f:
        subprocess.call([str(LKH), str(par)], stdout=f,
                        stderr=subprocess.STDOUT, cwd=d)
    wall = time.time() - t0
    log = (d / "log").read_text()
    pre = None
    for tok in log.split():
        pass
    import re
    m = re.search(r"Preprocessing time = ([0-9.]+)", log)
    if m:
        pre = float(m.group(1))
    trials = 0
    tp = d / "trials.csv"
    if tp.exists():
        trials = max(0, len(tp.read_text().splitlines()) - 1)
    best = None
    verified = False
    if (d / "tour.tsp").exists():
        try:
            tour = read_tour(d / "tour.tsp")
            ok, length, _ = check_tour(parse_tsplib(INST / f"{inst}.tsp"), tour)
            verified, best = ok, (length if ok else None)
        except Exception:
            best = None
    # anytime cost from the trace: min over trial records with time <= budget
    anytime = None
    if tp.exists():
        for line in tp.read_text().splitlines()[1:]:
            parts = line.split(",")
            try:
                t, c = float(parts[1]), int(parts[2])
            except Exception:
                continue
            if t <= budget and (anytime is None or c < anytime):
                anytime = c
    row = {"instance": inst, "budget": budget, "seed": seed, "variant": name,
           "pre_s": pre, "trials": trials, "cost_at_budget": anytime,
           "final_cost": best, "verified": verified, "wall_s": wall,
           "load": os.getloadavg()[0]}
    (d / "meta.json").write_text(json.dumps(row, indent=1))
    return row


def main() -> int:
    insts = sys.argv[1].split(",") if len(sys.argv) > 1 else ["fl1400", "d1291"]
    budgets = [float(x) for x in (sys.argv[2].split(",") if len(sys.argv) > 2 else ["2", "10"])]
    seeds = [int(x) for x in (sys.argv[3].split(",") if len(sys.argv) > 3 else ["1", "2", "3"])]
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    with open(OUT / "cells.jsonl", "a") as fh:
        for inst in insts:
            for b in budgets:
                for s in seeds:
                    for name, extra in VARIANTS.items():
                        r = run(inst, b, s, name, extra)
                        rows.append(r)
                        fh.write(json.dumps(r) + "\n")
                        fh.flush()
                        print(f"{inst:8s} {b:4g}s s{s} {name:9s} "
                              f"pre={r['pre_s']} trials={r['trials']:4d} "
                              f"cab={r['cost_at_budget']} fin={r['final_cost']}",
                              flush=True)
    # summary
    import statistics as st
    print("\ninstance budget variant  mean_cab  gap_ppm  mean_trials  mean_pre")
    for inst in insts:
        for b in budgets:
            for name in VARIANTS:
                sel = [r for r in rows if r["instance"] == inst and r["budget"] == b
                       and r["variant"] == name and r["cost_at_budget"]]
                if not sel:
                    print(f"{inst:8s} {b:4g}   {name:9s}      DNF")
                    continue
                cab = st.mean(r["cost_at_budget"] for r in sel)
                opt = OPT.get(inst)
                ppm = (cab - opt) / opt * 1e6 if opt else float("nan")
                print(f"{inst:8s} {b:4g}   {name:9s} {cab:9.0f} {ppm:8.0f} "
                      f"{st.mean(r['trials'] for r in sel):10.1f} "
                      f"{st.mean(r['pre_s'] or 0 for r in sel):9.2f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
