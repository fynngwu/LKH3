#!/usr/bin/env python3
"""M2: equal-budget, 5-seed campaign on the 200 Suffering-TSP instances.

Design
------
* One cell = one fresh process, one (instance, solver, budget, seed).
* All arms get the same wall-clock budget and a pinned core; the core is
  assigned round-robin from a pool of 16, and the campaign never exceeds 12
  concurrent processes (the host is shared).
* Budgets: 0.1, 1, 10 s for the seed-sensitive arms; 60 s is added later for
  the instances classified as hard.  GA-EAX-original has no cutoff and a fixed
  RNG seed, so it is run once per instance at 10 s and 60 s only.
* Resumable: a cell already present in ``campaign.jsonl`` is skipped.
* No optimum, reference tour or candidate file is passed to any solver.

Usage
-----
    .venv/bin/python tsp/routes/r8_m2/campaign.py --workers 12
    .venv/bin/python tsp/routes/r8_m2/campaign.py --budgets 60 --seeds 1 2 3 4 5 \
        --instances-from hard.txt
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import json
import queue
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from tsp.routes.r8_common.runner import run_cell  # noqa: E402

INST = ROOT / "data" / "raw" / "suffering" / "Suffering_TSP" / "INSTANCES"
OUT = ROOT / "tsp" / "routes" / "r8_m2" / "data"
LEDGER = OUT / "campaign.jsonl"


def key(d: dict) -> str:
    return f"{d['solver']}|{d['instance']}|{d['budget']}|{d['seed']}"


def load_done() -> set[str]:
    done: set[str] = set()
    if LEDGER.exists():
        for line in LEDGER.read_text().splitlines():
            try:
                done.add(key(json.loads(line)))
            except Exception:
                pass
    return done


_CORES: "queue.Queue[int]" = queue.Queue()
for _c in range(8, 24):
    _CORES.put(_c)


def one(solver: str, name: str, budget: float, seed: int) -> dict:
    """Run one cell on a core that no other active cell is using."""
    core = _CORES.get()
    try:
        path = INST / f"{name}.tsp"
        cell = run_cell(solver, path, budget, seed, OUT, core=core)
        d = cell.to_dict()
        d["solver"] = solver
        d["instance"] = name
        d["core"] = core
        return d
    finally:
        _CORES.put(core)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--budgets", type=float, nargs="+", default=[0.1, 1.0, 10.0])
    ap.add_argument("--seeds", type=int, nargs="+", default=[1, 2, 3, 4, 5])
    ap.add_argument("--solvers", nargs="+",
                    default=["lkh2", "lkh3", "lkh3-multi", "lkh3-gen",
                             "eax-restart", "eax-orig"])
    ap.add_argument("--workers", type=int, default=12)
    ap.add_argument("--limit", type=int, default=0,
                    help="stop after this many new cells (0 = all)")
    ap.add_argument("--instances-from", type=Path, default=None,
                    help="text file with one instance stem per line")
    ap.add_argument("--include-eax-orig", action="store_true", default=True)
    args = ap.parse_args()

    if args.instances_from:
        names = [ln.strip() for ln in args.instances_from.read_text().splitlines()
                 if ln.strip() and not ln.startswith("#")]
    else:
        names = sorted(p.stem for p in INST.glob("*.tsp"))

    jobs: list[tuple[str, str, float, int]] = []
    for solver in args.solvers:
        for name in names:
            for budget in args.budgets:
                seeds = args.seeds
                if solver == "eax-orig":
                    # Deterministic (fixed seed 1111) and no cutoff: one cell
                    # per budget is the whole information.
                    seeds = [1]
                    if budget < 10:
                        continue
                for seed in seeds:
                    jobs.append((solver, name, budget, seed))

    done = load_done()
    todo = [j for j in jobs if f"{j[0]}|{j[1]}|{j[2]:g}|{j[3]}" not in done]
    if args.limit:
        todo = todo[:args.limit]
    print(f"{len(names)} instances; {len(jobs)} jobs; {len(done)} done; "
          f"{len(todo)} to run", flush=True)

    t0 = time.time()
    n_ok = 0
    with cf.ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs = {ex.submit(one, s, n, b, sd): (s, n, b, sd)
                for (s, n, b, sd) in todo}
        for k, f in enumerate(cf.as_completed(futs), 1):
            try:
                d = f.result()
            except Exception as e:  # keep the campaign alive; record the cell
                s, n, b, sd = futs[f]
                d = {"solver": s, "instance": n, "budget": b, "seed": sd,
                     "status": "runner_error", "error": repr(e), "cost": None,
                     "verified_cost": None, "wall": None, "n": None,
                     "verified": False}
            with open(LEDGER, "a") as fh:
                fh.write(json.dumps(d, sort_keys=True) + "\n")
            n_ok += 1
            if k % 25 == 0 or k == len(todo):
                el = time.time() - t0
                print(f"[{k}/{len(todo)}] {el:.0f}s  {d['solver']:11s} "
                      f"{d['instance']:14s} b={d['budget']:g} s={d['seed']} "
                      f"{d['status']:12s} cost={d.get('verified_cost')}", flush=True)
    print(f"done {n_ok} cells in {time.time()-t0:.0f}s; ledger {LEDGER}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
