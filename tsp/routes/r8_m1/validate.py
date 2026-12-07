#!/usr/bin/env python3
"""M1: independent validation of the five strong-solver baselines.

For each (solver, instance) cell:
  * run one fresh process under a wall-clock budget on a pinned core,
  * verify the produced tour from the raw TSPLIB coordinates,
  * compare the verified cost with the published optimum,
  * record the solver-printed cost separately.

A solver passes only if a verified tour equals the published optimum.  This is
a *correctness* check, not a performance experiment: the budget is generous
(20-120 s) and the seed is fixed at 1.

Usage
-----
    .venv/bin/python tsp/routes/r8_m1/validate.py [--workers 8] [--out DIR]
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from tsp.routes.r8_common.runner import LKH3, run_cell  # noqa: E402

TSPLIB = ROOT / "data" / "raw" / "tsplib" / "instances"
SUFFERING = ROOT / "data" / "raw" / "suffering" / "Suffering_TSP" / "INSTANCES"
OPTIMA = json.loads((ROOT / "data" / "raw" / "tsplib" / "published_optima.json").read_text())["values"]

CASES = [
    ("eil51", 20.0),
    ("berlin52", 20.0),
    ("ch130", 20.0),
    ("kroA100", 20.0),
    ("eil101", 20.0),
    ("att532", 30.0),
    ("pr1002", 30.0),
    ("pr2392", 40.0),
]
SOLVERS = ["lkh2", "lkh3", "lkh3-gen", "eax-restart", "eax-orig", "concorde"]
EAX_ORIG_MAX_N = 1002


def optimum(name: str) -> int | None:
    v = OPTIMA.get(name)
    if isinstance(v, dict):
        return v.get("_plain")
    return v


def one(solver: str, name: str, budget: float, outdir: Path, core: int) -> dict:
    path = TSPLIB / f"{name}.tsp"
    if solver == "eax-orig":
        from tsp.harness import parse_tsplib
        if parse_tsplib(path).n > EAX_ORIG_MAX_N:
            return {"solver": solver, "instance": name, "status": "skipped",
                    "reason": f"original GA-EAX is O(n^2) and has no cutoff; n>{EAX_ORIG_MAX_N}"}
    cell = run_cell(solver, path, budget, 1, outdir, core=core)
    d = cell.to_dict()
    d["published_optimum"] = optimum(name)
    d["gap_pct"] = (None if cell.verified_cost is None or not optimum(name)
                    else 100.0 * (cell.verified_cost - optimum(name)) / optimum(name))
    d["pass"] = (cell.verified_cost is not None and optimum(name) is not None
                 and cell.verified_cost == optimum(name))
    return d


def probe_crossover(outdir: Path, core: int) -> dict:
    import re
    import subprocess
    import time
    outdir.mkdir(parents=True, exist_ok=True)
    par = outdir / "probe.par"
    par.write_text(
        f"PROBLEM_FILE = {SUFFERING / 'eax_100_83.tsp'}\n"
        "RUNS = 200\nSEED = 1\n"
        "TIME_LIMIT = 0.1\nTOTAL_TIME_LIMIT = 5\n"
        f"TOUR_FILE = {outdir / 'probe.tour'}\n"
        "TRACE_LEVEL = 1\nPOPULATION_SIZE = 10\n"
        "CROSSOVER = EAX 30\nRECOMBINATION = EAX\n")
    log = outdir / "probe.log"
    t0 = time.time()
    with open(log, "wb") as f:
        subprocess.run(["taskset", "-c", str(core), str(LKH3), str(par)],
                       stdout=f, stderr=subprocess.STDOUT, timeout=30)
    text = log.read_text(errors="replace")
    return {
        "solver": "lkh3-gen", "instance": "eax_100_83", "status": "ok",
        "wall": time.time() - t0,
        "published_optimum": None,
        "purpose": "confirm CROSSOVER=EAX is executed, not merely parsed",
        "crossover_events": text.count("Crossover("),
        "merge_events": text.count("Merged with"),
        "population_lines": text.count("Population:"),
        "runs": len(re.findall(r"^Run \d+:", text, re.M)),
        "printed_cost": (re.search(r"Cost\.min\s*=\s*(\d+)", text) or [None, None])[1],
        "pass": text.count("Crossover(") > 0,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--out", type=Path, default=ROOT / "tsp" / "routes" / "r8_m1" / "data")
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    jobs = []
    i = 0
    for solver in SOLVERS:
        for name, budget in CASES:
            jobs.append((solver, name, budget, 4 + (i % 20)))
            i += 1

    t0 = time.time()
    rows: list[dict] = []
    with cf.ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs = [ex.submit(one, s, n, b, args.out, c) for s, n, b, c in jobs]
        for f in cf.as_completed(futs):
            rows.append(f.result())
            r = rows[-1]
            print(f"{r['solver']:12s} {r['instance']:10s} {r['status']:16s} "
                  f"verified={r.get('verified_cost')} opt={r.get('published_optimum')} "
                  f"pass={r.get('pass')} wall={r.get('wall') and round(r['wall'], 2)}", flush=True)

    # Crossover probe: a cell where LKH's population actually grows.  This is
    # a functionality check, not a timed experiment: the short per-run limit
    # creates diversity, and the 5 s total gives the genetic loop time to fire.
    probe_d = probe_crossover(args.out / "probe", core=21)
    rows.append(probe_d)

    (args.out / "m1_validation.json").write_text(json.dumps(rows, indent=1))
    ok = sum(1 for r in rows if r.get("pass"))
    print(f"\n{ok}/{len(rows)} cells ok in {time.time()-t0:.1f}s")
    print(f"wrote {args.out/'m1_validation.json'}")
    return 0 if ok == len(rows) else 1


if __name__ == "__main__":
    raise SystemExit(main())
