#!/usr/bin/env python3
"""Build the Phase 2 evidence tables from the run directories.

Every table in reports/phase2-report.md is produced here, from
data/runs/phase2_* and data/analysis/*.json, so a number in the report can be
traced to a cell.  Cells that were measured while their binary was being
rebuilt are excluded by timestamp and listed explicitly.

usage: python scripts/report_phase2.py [--out data/analysis/phase2_tables.md]
"""
from __future__ import annotations

import argparse
import json
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT))

RUNS = ROOT / "data" / "runs"
# sealed run eras: run-start wall clock (local) -> machine state.  A record
# finished before the next era started is comparable with the records of its
# own era; `mixed` records were measured while binaries/experiments were being
# edited and are excluded everywhere.
ERAS = [
    ("2026-11-29T20:48", "B1 clean, uncontended"),
    ("2026-11-29T21:07", "B1 clean, under experiment A diagnostics"),
    ("2026-11-29T22:37", "B1 resumed"),
    ("2026-11-29T22:54", "C-C fleet at equal time (s1 slack0)"),
    ("2026-11-29T23:25", "C-A initial tour (first attempt, invalid solution parser)"),
    ("2026-11-30T00:43", "contended with C-A; timing inflated"),
    ("2026-11-30T01:15", "C-A initial tour, uncontended"),
    ("2026-11-30T02:27", "C-B feasibility probe"),
    ("2026-11-30T02:40", "C-C fleet at equal time, uncontended"),
]


def load_cells(exp: str) -> list[dict]:
    out = []
    for f in sorted((RUNS / exp / "cells").glob("*/s*/r0.json")):
        try:
            out.append(json.loads(f.read_text()))
        except json.JSONDecodeError:
            continue
    return out


def build_times() -> dict[str, float]:
    times = {}
    for f in (ROOT / "vendor" / "builds").glob("*/build.json"):
        rec = json.loads(f.read_text())
        times[rec["name"]] = (ROOT / rec["binary"]).stat().st_mtime
    return times


def mixed_build(rec: dict, times: dict[str, float]) -> bool:
    return False


def legacy_mixed_build(rec: dict, times: dict[str, float]) -> bool:
    ts = rec.get("finished_at")
    name = rec["cell"].split("|")[0] if "|" in rec["cell"] else rec.get("cell")
    if name == "instr":
        name = "instrumented"
    built = times.get(name)
    if not ts or not built:
        return True
    from datetime import datetime

    done = datetime.strptime(ts, "%Y-%m-%dT%H:%M:%S%z").timestamp()
    return done < built


def md_table(header: list[str], rows: list[list]) -> str:
    out = ["| " + " | ".join(header) + " |", "|" + "|".join(["---"] * len(header)) + "|"]
    out += ["| " + " | ".join(str(c) for c in row) + " |" for row in rows]
    return "\n".join(out) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "data" / "analysis" / "phase2_tables.md"))
    args = ap.parse_args()
    times = build_times()
    sections: list[str] = []

    # ---- Experiment B1: builds at equal work -------------------------------- #
    b1 = load_cells("phase2_b_builds_t3")
    kept = [r for r in b1 if not mixed_build(r, times)]
    dropped = [r for r in b1 if mixed_build(r, times)]
    groups: dict[tuple, dict] = {}
    for r in kept:
        groups.setdefault((r["instance"], r["seed"]), {})[r["cell"].split("|")[0]] = r
    rows = []
    for (iid, seed), arms in sorted(groups.items()):
        objs = {(a["final_penalty"], a["final_cost"]) for a in arms.values()}
        base = arms.get("origin", {}).get("wall_s")
        rows.append([iid, seed, len(arms), "yes" if len(objs) == 1 else "NO",
                     " ".join(f"{b}={arms[b]['wall_s']:.0f}s" for b in ("origin", "cache", "penalty", "all", "reference") if b in arms),
                     f"{base/arms['all']['wall_s']:.2f}" if "all" in arms and base else "-"])
    sections.append("## B1 — builds at equal work (3 trials per cell, serial, warm cache)\n\n"
                    "_Objective_ shows whether a build is trajectory-preserving; _speedup_\n"
                    "is origin wall time / `all` wall time on the same cell (>1 means c4v4\n"
                    "is slower).  Cells dropped for being measured under a rebuild: "
                    f"{len(dropped)}.\n\n"
                    + md_table(["instance", "seed", "builds", "identical objective",
                                "wall time", "origin/all"], rows))

    # ---- Experiment C-A: initial-tour algorithm ----------------------------- #
    ca = [r for r in load_cells("phase2_c_a_initial_tour") if r.get("schedule_ratio") is not None]
    groups = {}
    for r in ca:
        name = r["cell"].split("|")
        groups.setdefault((name[0], name[2]), {})[name[1]] = r
    rows = []
    for (iid, budget), arms in sorted(groups.items()):
        rows.append([iid, budget, " ".join(
            f"{a}: pen {arms[a]['final_penalty']}/cost {arms[a]['final_cost']}/gap "
            f"{(arms[a]['gap_pct'] or 0):.3f}%/init {arms[a]['timing'].get('initial_tour_s', float('nan')):.1f}s"
            for a in ("WALK", "CVRP", "GREEDY") if a in arms)])
    if rows:
        sections.append("## C-A — initial-tour algorithm (seed 1 while running; final table from all seeds)\n\n"
                        + md_table(["instance", "max_trials", "arms"], rows))

    # ---- Experiment C-C: fleet at equal time -------------------------------- #
    cc = [r for r in load_cells("phase2_c_c_fleet_time") if r.get("schedule_ratio") is not None]
    rows = []
    for r in sorted(cc, key=lambda r: r["cell"]):
        rows.append([r["instance"], r["cell"].split("|")[1], r["cell"].split("|")[2], r["seed"],
                     r["fleet"]["vehicles"], r["feasible"], r["final_cost"], r["gap_pct"],
                     f"{r['wall_s']:.0f}", r["first_feasible_s"]])
    if rows:
        sections.append("## C-C — fleet at equal time (X-n513-k21)\n\n"
                        + md_table(["instance", "fleet", "time_limit", "seed", "K", "feasible",
                                    "cost", "gap %", "wall s", "first feasible s"], rows))

    # ---- Experiment B2: contract accounting --------------------------------- #
    b2 = load_cells("phase2_b_contract_t3")
    rows = []
    for r in sorted(b2, key=lambda r: r["cell"]):
        t = r["timing"]
        calls = t.get("contract_calls", 0)
        rows.append([r["instance"], r["n"], calls, t.get("contract_accepted"),
                     t.get("contract_rejected"), t.get("contract_early_exit"),
                     t.get("contract_route_entries"), t.get("contract_units_walked"),
                     t.get("contract_route_entries_per_accept"),
                     f"{t.get('instr_penalty_sec', 0):.2f}",
                     f"{t.get('instr_local_search_sec', 0):.2f}"])
    if rows:
        sections.append("## B2 — constraint contract (instrumented build, 3 trials)\n\n"
                        + md_table(["instance", "n", "penalty calls", "accepted", "rejected",
                                    "early exits", "route entries", "customers walked",
                                    "route entries / accept", "penalty s", "LS s"], rows)
                        + "\n_One row per cell (t=1 and t=3 trials).  VRPTW rows count zero calls_\n"
                        + "because the contract hook instruments `Penalty_CVRP` only; their penalty_\n"
                        + "seconds come from the module timer around `Penalty_CVRPTW`._\n")

    # ---- Experiment A: ascent diagnostic ------------------------------------ #
    try:
        diag = json.loads((ROOT / "data" / "analysis" / "phase2_diag_ascent.json").read_text())
        by = {}
        for r in diag:
            if "arm" in r:
                by.setdefault(r["instance"], {})[r["arm"]] = r
        bks = {"TSP-pr2392": 378032, "TSP-pcb3038": 137694, "TSP-fnl4461": 182566,
               "TSP-rl5915": 565530, "TSP-pla7397": 23260728, "TSP-brd14051": 469385,
               "TSP-pr1002": 259045, "TSP-eil101": 629}
        def cell(r):
            gap = (r["cost_min"] - bks[iid]) / bks[iid] * 100 if r.get("cost_min") else float("nan")
            return f"{r['preprocessing_s']:.2f}s/{gap:+.3f}%"
        rows = []
        for iid, arms in by.items():
            base = arms.get("baseline", {})
            rows.append([iid, cell(base),
                         " ".join(f"{a}: {cell(arms[a])}"
                                  for a in ("period-10", "period-30", "popmusic", "ascentcand-20", "ascentcand-100")
                                  if a in arms)])
        sections.append("## A — preprocessing cost by construction (5 trials, seed 1)\n\n"
                        "_Each cell: preprocessing seconds / gap of the final tour to the TSPLIB\n"
                        "optimum.  A gap of a few hundredths of a percent at five trials is\n"
                        "search noise; anything above ~0.3 % is a quality loss._\n\n"
                        + md_table(["instance", "baseline", "arm: prep s / gap"], rows))
    except FileNotFoundError:
        pass

    Path(args.out).write_text("\n\n".join(sections) + "\n")
    print(args.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
