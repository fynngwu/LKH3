#!/usr/bin/env python3
"""R4-LS: collect per-trial LKH traces on dev instances.

One process at a time, pinned (serial discipline, shared host).

  .venv/bin/python tsp/routes/r4_ls/collect.py --plan plan_dev.json [--dry]

Plan item:
  {"name": "pr1002", "n": 1002, "seeds": [1,2,3], "budgets": [2,10],
   "mode": "wall" | "trials" | "wall_max_trials", "max_trials": 50000}

* mode wall           : TIME_LIMIT = B, MAX_TRIALS = Dimension (LKH default)
* mode trials         : MAX_TRIALS = T, TIME_LIMIT = large  (fixed trial budget;
                        TIME_LIMIT is inert by design -> see METHODS notes)
* mode wall_max_trials: TIME_LIMIT = B, MAX_TRIALS = T (cel last-improvement
                        time fraction with a guaranteed number of trials)
Costs recorded are RAW distance lengths of the trial local optimum (LKH
internal GainType), so any penalty-free TSP is comparable; no reference optimum
is ever read here.
"""
import argparse
import json
import os
import resource
import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
BIN = ROOT / "vendor" / "builds" / "r4-src-ls" / "LKH"
INST = ROOT / "data" / "raw" / "tsplib" / "instances"
DATA = Path(__file__).resolve().parent / "data"
CORE = os.environ.get("R4LS_CORE", "7")


def params(name, seed, mode, budget, max_trials):
    p = {
        "PROBLEM_FILE": str(INST / f"{name}.tsp"),
        "RUNS": 1,
        "SEED": seed,
        "TRACE_LEVEL": 1,
        "OUTPUT_TOUR_FILE": "best.tour",
    }
    if mode == "wall":
        p["TIME_LIMIT"] = f"{budget:g}"
        if max_trials:
            p["MAX_TRIALS"] = max_trials
    elif mode == "trials":
        p["MAX_TRIALS"] = max_trials
        p["TIME_LIMIT"] = 10 ** 6
    elif mode == "wall_max_trials":
        p["TIME_LIMIT"] = f"{budget:g}"
        p["MAX_TRIALS"] = max_trials
    else:
        raise SystemExit(f"bad mode {mode}")
    return p


def run_cell(name, seed, mode, budget, max_trials, tag):
    d = DATA / "raw" / tag / name / f"b{budget_glue(budget)}_{mode}" / f"s{seed}"
    if (d / "meta.json").exists():
        return d, "skip"
    d.mkdir(parents=True, exist_ok=True)
    p = params(name, seed, mode, budget, max_trials)
    p["R4_TRACE_FILE"] = "trace.tsv"
    par = d / "run.par"
    par.write_text("".join(f"{k} = {v}\n" for k, v in p.items()))
    load = Path("/proc/loadavg").read_text().split()[0]
    t0 = time.time()
    with open(d / "solver.log", "w") as lg:
        rc = subprocess.run(["taskset", "-c", CORE, str(BIN), str(par)],
                            cwd=d, stdout=lg, stderr=subprocess.STDOUT,
                            timeout=3600).returncode
    wall = time.time() - t0
    ru = resource.getrusage(resource.RUSAGE_CHILDREN)
    meta = {"name": name, "seed": seed, "mode": mode, "budget": budget,
            "max_trials": max_trials, "params": p, "rc": rc, "wall": wall,
            "load_at_start": load, "core": CORE,
            "binary": str(BIN), "utc": time.strftime("%Y-%m-%dT%H:%M:%S")}
    (d / "meta.json").write_text(json.dumps(meta, indent=1))
    if rc != 0:
        print(f"  FAIL rc={rc} {d}")
    return d, "done"


def budget_glue(b):
    return f"{b:g}" if b is not None else "T"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan", required=True)
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    plan = json.loads(Path(a.plan).read_text())
    tag = plan.get("tag", Path(a.plan).stem)
    cells = []
    for it in plan["items"]:
        mt = it.get("max_trials")
        for b in it.get("budgets") or [None]:
            for s in it["seeds"]:
                cells.append((it["name"], s, it["mode"], b, mt, tag))
    print(f"{len(cells)} cells, tag={tag}, binary={BIN}")
    load0 = Path("/proc/loadavg").read_text().strip()
    print("load before:", load0)
    if a.dry:
        return
    t0 = time.time()
    for i, c in enumerate(cells):
        d, st = run_cell(*c)
        if st == "done":
            print(f"[{i+1}/{len(cells)}] {c[0]} s{c[1]} {c[2]} b{c[3]} T{c[4]} "
                  f"wall={(json.loads((d/'meta.json').read_text()))['wall']:.1f}s", flush=True)
    print(f"total {time.time()-t0:.1f}s; load after: {Path('/proc/loadavg').read_text().strip()}")


if __name__ == "__main__":
    main()
