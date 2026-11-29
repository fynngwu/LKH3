"""Experiment B -- is there removable cost left in constraint checking?

Three parts, cheapest first:

The fleet rule is fixed once, in `lkhbench/problems.py` (Gate 0 calibration on
the dev instances); every cell records the fleet it used.  Cells at 20 trials on
X-n101-k25 cost 3-15 minutes each, so only build comparisons at small budgets
and the contract accounting are affordable inside this phase.

B1  Build comparison at equal *work*: the five Gate 0 builds (origin, cache,
    penalty, all, reference) on the same cells, measuring (a) whether the
    objective is bit-identical and (b) true serial, warm-cache wall time.

B2  Contract accounting: how many route scans one accepted improvement needs,
    and how much of the scanning happens inside rejected candidates.  Measured
    with the instrumented build (its counts are exact; its overhead is measured
    separately in B2a).

usage:
    python -m experiments.exp_b_constraint builds [--trials N] [--slack FRAC]
    python -m experiments.exp_b_constraint contract [--trials N] [--slack FRAC]
    python -m experiments.exp_b_constraint builds [--trials 3]
    python -m experiments.exp_b_constraint contract
"""
from __future__ import annotations

import argparse
import json
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from experiments.harness import (  # noqa: E402
    ROOT as _ROOT,
    RUNS,
    Cell,
    build_from_manifest,
    load_instance,
    published_routes,
    routing_instances,
    run_cell,
    run_experiment,
)


# --------------------------------------------------------------------------- #
# B1: builds at equal work
# --------------------------------------------------------------------------- #
BUILDS = ("origin", "cache", "penalty", "all", "reference")


def builds(instances, trials: int, slack: float, seeds=(1, 2)) -> list[dict]:
    binaries = {b: build_from_manifest(b) for b in BUILDS}
    cells = [Cell(name=f"{b}|{iid}|s{seed}|t{trials}", binary=binaries[b], instance=iid,
                  seed=seed, max_trials=trials, vehicle_slack=slack)
             for iid in instances for seed in seeds for b in BUILDS]
    recs = run_experiment(f"phase2_b_builds_t{trials}", cells)
    return recs


# --------------------------------------------------------------------------- #
# B2: contract accounting
# --------------------------------------------------------------------------- #
def contract(instances, trials: int, slack: float) -> list[dict]:
    binary = ROOT / "vendor" / "lkh3-instrumented" / "LKH"
    if not binary.exists():
        raise SystemExit("instrumented build missing: python scripts/build_profiled.py --which instrumented")
    cells = [Cell(name=f"instr|{iid}|t{trials}", binary=binary, instance=iid,
                  max_trials=trials, vehicle_slack=slack, workdir=RUNS / "phase2_b_contract_t3" / "cells" / f"instr|{iid}|t{trials}" / "s1")
             for iid in instances]
    # One trial is where the constraint problem is sharpest: no trial by trial
    # recovery, the first attempt has to cope with the initial tour.
    cells += [Cell(name=f"instr|{iid}|t1", binary=binary, instance=iid, max_trials=1,
                   vehicle_slack=slack,
                   workdir=RUNS / "phase2_b_contract_t3" / "cells" / f"instr|{iid}|t1" / "s1")
              for iid in instances]
    return run_experiment(f"phase2_b_contract_t{trials}", cells)


# --------------------------------------------------------------------------- #
# reporting helpers (used by scripts/report_phase2.py)
# --------------------------------------------------------------------------- #
def summarise_builds(recs: list[dict]) -> list[dict]:
    """Per (instance, seed): identical objective across builds? and their times."""
    groups: dict[tuple, list[dict]] = {}
    for r in recs:
        key = (r["instance"], r["seed"])
        groups.setdefault(key, []).append(r)
    rows = []
    for (iid, seed), rs in sorted(groups.items()):
        objs = {(r["final_penalty"], r["final_cost"]) for r in rs}
        times = {r["cell"].split("|")[0]: r["wall_s"] for r in rs}
        base = times.get("origin")
        rows.append({
            "instance": iid, "seed": seed,
            "identical_objective": len(objs) == 1,
            "objective": sorted(objs)[0] if len(objs) == 1 else sorted(objs),
            "wall_s": times,
            "speedup_vs_origin": {b: (base / t if t else None) for b, t in times.items()},
        })
    return rows


def mean_speedups(rows: list[dict]) -> dict[str, float]:
    out = {}
    for b in BUILDS:
        vals = [r["speedup_vs_origin"][b] for r in rows
                if r["speedup_vs_origin"].get(b) and r["speedup_vs_origin"].get("origin")]
        out[b] = statistics.median(vals) if vals else float("nan")
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("task", choices=["builds", "contract"])
    ap.add_argument("--instances", nargs="*", default=None)
    ap.add_argument("--trials", type=int, default=None)
    ap.add_argument("--slack", type=float, default=None,
                    help="fleet slack fraction (default: the Gate 0 rule)")
    args = ap.parse_args()
    from lkhbench.problems import DEFAULT_SLACK_FRACTION
    slack = args.slack if args.slack is not None else DEFAULT_SLACK_FRACTION

    if args.task == "builds":
        recs = builds(args.instances or routing_instances(), args.trials or 3, slack)
        print(json.dumps(mean_speedups(summarise_builds(recs)), indent=1))
    else:
        contract(args.instances or ["CVRP-X-n101-k25", "CVRP-X-n331-k15", "CVRP-X-n513-k21"],
                 args.trials or 3, slack)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
