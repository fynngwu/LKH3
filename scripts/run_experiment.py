#!/usr/bin/env python3
"""Run an experiment definition from experiments/. Long batches only.

Usage:
    python scripts/run_experiment.py baseline          # dev+val instances
    python scripts/run_experiment.py baseline --workers 8
    python scripts/run_experiment.py scan --split scan --only TSP-rl5915
    python scripts/run_experiment.py baseline --report # aggregate only
    python scripts/run_experiment.py baseline --vehicle-slack -1  # Phase 1 fleet rule

Every experiment is defined in `experiments/<name>.py` as a function
``build(**kwargs) -> Experiment``.  Keeping definitions in code (not a DSL)
means a config's parameters are reviewable in one place and diffable in git.

Concurrency and memory: LKH-3 is single-threaded; each worker runs one LKH
process.  Peak memory is dominated by one instance per worker, so
``--workers`` also caps memory.  Default is 4 to leave a large machine
usable during long batches.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from lkhbench.runner import collect, run_experiment, summarize, write_csv  # noqa: E402


def load_def(name: str):
    path = ROOT / "experiments" / f"{name}.py"
    if not path.exists():
        raise SystemExit(f"no experiment definition at {path}")
    spec = importlib.util.spec_from_file_location(f"exp_{name}", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("experiment")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--only", nargs="*", default=None, help="restrict to these instance ids")
    ap.add_argument("--split", default=None, help="override the instance split selection")
    ap.add_argument("--fresh", action="store_true", help="recompute cells even if present")
    ap.add_argument("--report", action="store_true", help="only aggregate existing cells")
    ap.add_argument("--time-limit", type=float, default=None, help="override time limit")
    ap.add_argument("--runs", type=int, default=None, help="override RUNS")
    ap.add_argument("--max-trials", type=int, default=None,
                    help="equal-work budget: fix MAX_TRIALS instead of wall clock")
    ap.add_argument("--vehicle-slack", type=float, default=0.05,
                    help="fleet = smallest K with capacity slack >= this fraction "
                         "(Phase 2 Gate 0 calibration); use -1 for LKH's own "
                         "inference, as Phase 1 did")
    args = ap.parse_args()

    mod = load_def(args.experiment)
    kwargs = {}
    if args.split:
        kwargs["split"] = args.split
    if args.time_limit:
        kwargs["time_limit_s"] = args.time_limit
    if args.runs:
        kwargs["runs"] = args.runs
    if args.max_trials:
        kwargs["max_trials"] = args.max_trials
    exp = mod.build(**kwargs)

    exp_dir = ROOT / "data" / "runs" / exp.name
    if not args.report:
        exp_dir = run_experiment(
            exp,
            max_workers=args.workers,
            resume=not args.fresh,
            only=args.only,
            vehicle_slack=None if args.vehicle_slack < 0 else args.vehicle_slack,
        )
    rows = collect(exp_dir)
    write_csv(rows, exp_dir / "results.csv")
    summary = summarize(rows)
    (exp_dir / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")

    print(f"\n{len(rows)} cells -> {exp_dir / 'results.csv'}")
    print(f"{'config':22s} {'instance':20s} {'n':>6s} {'feas':>5s} {'gap%':>8s} {'best%':>8s} {'wall_s':>8s}")
    for s in summary:
        g = f"{s['mean_gap_pct']:.3f}" if s["mean_gap_pct"] is not None else "-"
        b = f"{s['best_gap_pct']:.3f}" if s["best_gap_pct"] is not None else "-"
        print(f"{s['config']:22s} {s['instance']:20s} {s['n']:6d} "
              f"{s['feasibility_rate']:5.2f} {g:>8s} {b:>8s} {s['mean_wall_s']:8.1f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
