"""Experiment C -- does initial feasibility and initial quality matter for the
final result, at equal work and at equal time?

Treatments, all on the *same* build and fleet:

C-A  initial-tour quality, at a small and a medium trial budget.
     LKH's `INITIAL_TOUR_FILE` cannot express a routing solution (Gate 0), but
     `INITIAL_TOUR_ALGORITHM` can: LKH ships a Clarke-Wright variant (CVRP),
     a greedy nearest-neighbour tour, and a nearest-neighbour-then-spacefilling
     tour (TSP, and the same construction for routing data).  Comparing these
     separates "cheap constructive start" from "savings-based start".

C-B  feasibility, in the regime where feasibility is the problem: a large
     instance at a *small* trial budget.  `MAX_TRIALS = 1` exposes one trial
     started from LKH's own initial tour; `MAX_TRIALS = 2` adds one kick.
     Whether one trial from a feasible-or-not start reaches feasibility is the
     cleanest measurement of "does the start decide feasibility".

C-C  fleet (the start *geometry*), at equal time and at equal trials.

C-D  an *oracle bound*: the published best-known cost, never an algorithm
     result.  It answers "how much of the final gap is still there once the
     input costs nothing?".

usage:
    python -m experiments.exp_c_initial --task A --seeds 1 2 3
    python -m experiments.exp_c_initial --task B [--instances ...] --trials 1 2
    python -m experiments.exp_c_initial --task C
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from experiments.harness import (  # noqa: E402
    RUNS,
    Cell,
    build_from_manifest,
    run_experiment,
)

ALGORITHMS = ("WALK", "CVRP", "GREEDY")
# Budgets are chosen so that a cell costs <= ~150 s on this machine (X-n513
# needs ~20 s per trial at 3 trials' worth of search, X-n331 ~30 s); the
# question at small budgets is whether the start matters, not final quality.
TASK_A = {"CVRP-X-n101-k25": (3, 20), "VRPTW-GH_C1_2_1": (3, 30),
          "CVRP-X-n331-k15": (3,), "CVRP-X-n513-k21": (5,)}
TASK_B = {"CVRP-X-n513-k21": (1, 3), "CVRP-X-n1001-k43": (1, 2),
          "VRPTW-GH_R1_4_1": (1, 2)}


def slack_from_rule() -> float:
    """Fleet rule from Gate 0 calibration (lkhbench.problems.DEFAULT_SLACK_FRACTION)."""
    from lkhbench.problems import DEFAULT_SLACK_FRACTION
    return DEFAULT_SLACK_FRACTION


def task_a(seeds, slack: float, instances=None) -> list[dict]:
    binary = build_from_manifest("origin")
    cells = []
    budgets = {iid: TASK_A.get(iid, (5,)) for iid in (instances or TASK_A)}
    for iid, budgets in budgets.items():
        for budget in budgets:
            for alg in ALGORITHMS:
                for seed in seeds:
                    cells.append(Cell(
                        name=f"{iid}|{alg}|t{budget}|s{seed}", binary=binary, instance=iid,
                        seed=seed, max_trials=budget, vehicle_slack=slack,
                        extra_params={"INITIAL_TOUR_ALGORITHM": alg}))
    return run_experiment("phase2_c_a_initial_tour", cells)


def task_b(instances, trials, seeds, slack: float) -> list[dict]:
    """Feasibility vs fleet at the smallest budgets where it is measurable."""
    binary = build_from_manifest("origin")
    cells = []
    budget = dict(zip(instances, trials)) if instances else TASK_B
    for iid in budget:
        if iid not in TASK_B:
            raise SystemExit(f"task B has no default budget for {iid}; pass --instances and --trials")
    for iid, tmax in budget.items():
        for sl in (0, slack):
            for seed in seeds:
                cells.append(Cell(
                    name=f"{iid}|slack{sl:g}|t{tmax}|s{seed}", binary=binary, instance=iid,
                    seed=seed, max_trials=tmax, vehicle_slack=sl))
    return run_experiment(f"phase2_c_b_feasibility_t{'-'.join(map(str, set(trials)))}", cells)


def task_c(instances, times, slack: float, seeds) -> list[dict]:
    """Fleet at equal *time* (the protocol that measures actual solving power)."""
    binary = build_from_manifest("origin")
    cells = []
    for iid in instances:
        for t in times:
            for sl in (0.0, slack):
                for seed in seeds:
                    cells.append(Cell(
                        name=f"{iid}|slack{sl:g}|T{t}s|s{seed}", binary=binary, instance=iid,
                        seed=seed, time_limit_s=t, vehicle_slack=sl))
    return run_experiment("phase2_c_c_fleet_time", cells)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--task", required=True, choices=["A", "B", "C"])
    ap.add_argument("--seeds", nargs="*", type=int, default=[1, 2, 3])
    ap.add_argument("--instances", nargs="*", default=None)
    ap.add_argument("--trials", nargs="*", type=int, default=None)
    ap.add_argument("--times", nargs="*", type=float, default=[60, 300])
    ap.add_argument("--slack", type=float, default=None)
    args = ap.parse_args()
    slack = args.slack if args.slack is not None else slack_from_rule()
    if args.task == "A":
        task_a(args.seeds, slack, args.instances)
    elif args.task == "B":
        ids = args.instances or list(TASK_B)
        trials = args.trials or [TASK_B[i][1] for i in ids]
        if len(trials) != len(ids):
            raise SystemExit("--trials must give one budget per --instances entry")
        task_b(ids, trials, args.seeds, slack)
    else:
        task_c(args.instances or ["CVRP-X-n331-k15", "CVRP-X-n513-k21"],
               args.times, slack, args.seeds)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
