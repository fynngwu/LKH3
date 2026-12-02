#!/usr/bin/env python3
"""Run LKH with per-trial instrumentation (R4 patch) over a grid of cells.

Usage (serial by default; never run this concurrently with benchmarks):

  .venv/bin/python research/solver-discovery/experiments/run_trials.py \
      --instances pr1002 d1291 --budgets 2 10 --seeds 1 2 \
      --out tsp/routes/r4_shared/trials --extra SEED=1

Writes <out>/<instance>/<budget>s/seed<seed>/{run.par, trials.csv, solver.log,
tour.tsp, meta.json}. The trials CSV schema:
  trial,time_s,cost,penalty,improved,prec

This driver deliberately does NOT decide quality; it only collects per-trial
records for analysis by the research routes.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from tsp.harness import parse_tsplib, read_tour, check_tour  # noqa: E402

LKH = ROOT / "vendor" / "builds" / "r4-src" / "LKH"
INST = ROOT / "data" / "raw" / "tsplib" / "instances"


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def run_cell(inst: str, budget: float, seed: int, out: Path, extra: dict) -> dict:
    d = out / inst / f"{budget:g}s" / f"seed{seed}"
    d.mkdir(parents=True, exist_ok=True)
    tsp = INST / f"{inst}.tsp"
    par = d / "run.par"
    params = {
        "PROBLEM_FILE": str(tsp),
        "OUTPUT_TOUR_FILE": str(d / "tour.tsp"),
        "RUNS": 1,
        "SEED": seed,
        "TIME_LIMIT": f"{budget:g}",
        "TRACE_LEVEL": 1,
        "R4_TRIAL_FILE": str(d / "trials.csv"),
    }
    params.update(extra)
    par.write_text("\n".join(f"{k} = {v}" for k, v in params.items()) + "\n")
    t0 = time.time()
    with open(d / "solver.log", "w") as log:
        rc = subprocess.call([str(LKH), str(par.resolve())], stdout=log, stderr=subprocess.STDOUT,
                             cwd=d)
    wall = time.time() - t0
    ok = length = None
    if (d / "tour.tsp").exists():
        try:
            tour = read_tour(d / "tour.tsp")
            inst_obj = parse_tsplib(tsp)
            ok, length, _ = check_tour(inst_obj, tour)
        except Exception as e:  # pragma: no cover
            ok, length = False, None
    meta = {"instance": inst, "budget": budget, "seed": seed, "params": params,
            "returncode": rc, "wall_s": wall, "verified": ok, "final_cost": length,
            "binary_sha256": sha256(LKH), "load": os.getloadavg(),
            "started": time.strftime("%Y-%m-%dT%H:%M:%S")}
    (d / "meta.json").write_text(json.dumps(meta, indent=1))
    return meta


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--instances", nargs="+", required=True)
    ap.add_argument("--budgets", nargs="+", type=float, required=True)
    ap.add_argument("--seeds", nargs="+", type=int, required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--extra", nargs="*", default=[],
                    help="Key=VALUE parameter overrides")
    a = ap.parse_args()
    extra = dict(kv.split("=", 1) for kv in a.extra)
    out = Path(a.out).resolve()
    rows = []
    for inst in a.instances:
        for b in a.budgets:
            for s in a.seeds:
                m = run_cell(inst, b, s, out, extra)
                rows.append(m)
                print(f"{inst:10s} {b:5g}s seed{s} rc={m['returncode']} "
                      f"cost={m['final_cost']} wall={m['wall_s']:.1f}")
                sys.stdout.flush()
    (out / "cells.json").write_text(json.dumps(rows, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
