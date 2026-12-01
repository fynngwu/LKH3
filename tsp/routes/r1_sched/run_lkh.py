#!/usr/bin/env python3
"""R1 lab driver: run LKH-3 cells directly (one process at a time), parse the
TRACE_LEVEL=1 log into phase timings + anytime trial events, and append a row
per cell to a CSV.  This exists because the shared harness keys run dirs by
(instance,budget,seed), so parameter sweeps would overwrite each other; this
driver keys by <tag> and records the full param dict.

Protocol: one LKH process at a time, pinned with taskset to a dedicated core.
TRACE_LEVEL=1 lines give, per trial, the cost and `Time = t` where t is measured
from the START OF FindTour, i.e. it EXCLUDES preprocessing.  We therefore store
both conventions:
  cost_at_budget_wall   : event counted only if preproc_s + t_event <= budget
                          (strict, true wall clock; this is what we report)
  cost_at_budget_legacy : harness convention, event counted if t_event <= budget
                          (under-counts preprocessing; kept for comparison)
Also `traj` = full (wall_time, cost) trajectory so a long TIME_LIMIT run can be
truncated at any budget B for anytime analysis (no post-budget improvement is
ever counted: we only look at events with wall <= B).

Usage:
  .venv/bin/python tsp/routes/r1_sched/run_lkh.py plan.json
  plan.json = {"csv": "tsp/routes/r1_sched/results/x.csv",
               "cells": [{"tag":..., "instance":..., "budget":..., "seed":...,
                          "params": {...}, "grace":..., "trace":1}, ...]}
  instance may be a suite name (u5k) or a path.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import signal
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
LKH = ROOT / "vendor" / "lkh3-official" / "LKH"
RUNS = ROOT / "tsp" / "runs" / "r1sched"

sys.path.insert(0, str(ROOT / "tsp"))
import harness  # noqa: E402  (read-only use of shared parser/checker)


def inst_path(name_or_path: str) -> Path:
    p = Path(name_or_path)
    if p.exists():
        return p.resolve()
    for s in harness.suite_instances():
        if s["name"] == name_or_path:
            return Path(s["path"]).resolve()
    raise SystemExit(f"unknown instance {name_or_path}")


RE_PREPROC = re.compile(r"Preprocessing time = ([0-9.]+) sec")
RE_ASCENT = re.compile(r"Ascent time = ([0-9.]+) sec")
RE_LB = re.compile(r"Lower bound = (-?[0-9.]+)")
RE_EVENT = re.compile(
    r"^\s*(?:\*|Run)\s+(\d+):\s+Cost = (\d+)(?:_(\d+))?,.*?Time = ([0-9.]+) sec")
RE_TLE = re.compile(r"\*\*\* Time limit exceeded \*\*\*")
RE_STAT = {k: re.compile(rf"{re.escape(k)}\s*=\s*([0-9.]+)")
           for k in ("Cost.min", "Trials.avg", "Time.total")}


def run_cell(cell: dict, csv_path: Path) -> dict:
    inst = inst_path(cell["instance"])
    name = inst.stem
    budget = float(cell["budget"])
    seed = int(cell.get("seed", 1))
    tag = cell["tag"]
    grace = float(cell["grace"]) if cell.get("grace") is not None else max(2.0, 0.3 * budget)
    trace = int(cell.get("trace", 1))
    core = cell.get("core", 4)
    d = RUNS / tag / name / f"{budget:g}s" / f"seed{seed}"
    d.mkdir(parents=True, exist_ok=True)
    out_tour = (d / "best.tour").resolve()
    params = {"PROBLEM_FILE": str(inst), "OUTPUT_TOUR_FILE": str(out_tour),
              "RUNS": "1", "SEED": str(seed), "TIME_LIMIT": f"{budget:g}",
              "TRACE_LEVEL": str(trace)}
    params.update({k: str(v) for k, v in (cell.get("params") or {}).items()})
    par = d / "run.par"
    par.write_text("".join(f"{k} = {v}\n" for k, v in params.items()))
    cmd = ["taskset", "-c", str(core), str(LKH), str(par)]
    t0 = time.monotonic()
    killed = False
    rc = None
    ru = None
    with open(d / "solver.log", "wb") as log:
        p = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT,
                             start_new_session=True, cwd=str(d))
        deadline = t0 + budget + grace
        while True:
            pid, status, rusage = os.wait4(p.pid, os.WNOHANG)
            if pid != 0:
                rc = os.waitstatus_to_exitcode(status)
                ru = rusage
                break
            if time.monotonic() > deadline:
                try:
                    os.killpg(os.getpgid(p.pid), signal.SIGKILL)
                except ProcessLookupError:
                    pass
                pid, status, rusage = os.wait4(p.pid, 0)
                rc = os.waitstatus_to_exitcode(status)
                ru = rusage
                killed = True
                break
            time.sleep(0.02)
        p.returncode = rc
    wall = time.monotonic() - t0
    text = (d / "solver.log").read_text(errors="replace")
    m = RE_PREPROC.search(text)
    preproc = float(m.group(1)) if m else None
    m = RE_ASCENT.search(text)
    ascent = float(m.group(1)) if m else None
    m = RE_LB.search(text)
    lb = float(m.group(1)) if m else None
    events = []  # (trial, trace_t, cost)
    for line in text.splitlines():
        m = RE_EVENT.match(line)
        if m:
            events.append((int(m.group(1)), float(m.group(4)),
                           int(m.group(3)) if m.group(3) else int(m.group(2))))
    tle = bool(RE_TLE.search(text))
    stats = {}
    for k, rx in RE_STAT.items():
        mm = rx.search(text)
        if mm:
            stats[k] = float(mm.group(1))
    # exact wall time of each event = preprocessing + trace time
    off = preproc if preproc is not None else 0.0
    ev_wall = [(off + t, c) for (_tr, t, c) in events]

    def cost_at(evs, b):
        best = None
        for t, c in evs:
            if t <= b + 1e-9:
                best = c if best is None else min(best, c)
        return best

    cab_wall = cost_at(ev_wall, budget)
    cab_legacy = cost_at([(t, c) for (_tr, t, c) in events], budget)
    # verified tour cost (LKH writes OUTPUT_TOUR_FILE on every improvement, and
    # also at the end; the file we check is the last written tour)
    final_cost = None
    verified = False
    if out_tour.exists():
        try:
            inst_obj = harness.parse_tsplib(inst)
            tour = harness.read_tour(out_tour)
            ok, length, _ = harness.check_tour(inst_obj, tour)
            if ok:
                final_cost, verified = length, True
        except Exception:
            pass
    row = dict(tag=tag, instance=name, n=0, budget=budget, seed=seed,
               params=json.dumps(cell.get("params") or {}, sort_keys=True),
               wall_s=round(wall, 3), killed=int(killed), rc=rc,
               preproc_s=preproc, ascent_s=ascent, lower_bound=lb,
               n_trials=len(events), tle=int(tle),
               first_trial_wall_s=(ev_wall[0][0] if ev_wall else None),
               min_trial_wall_s=(ev_wall[-1][0] if ev_wall else None),
               cost_at_budget_wall=cab_wall, cost_at_budget_legacy=cab_legacy,
               final_cost=final_cost, verified=int(verified),
               time_total_s=stats.get("Time.total"),
               cost_min=stats.get("Cost.min"),
               trials_avg=stats.get("Trials.avg"),
               maxrss_kb=(ru.ru_maxrss if ru else None))
    try:
        row["n"] = harness.parse_tsplib(inst).n
    except Exception:
        pass
    (d / "meta.json").write_text(json.dumps(row, indent=2, default=str))
    with open(d / "anytime.csv", "w") as f:
        f.write("wall_s,trace_t,cost\n")
        for (_tr, t, c) in events:
            f.write(f"{off + t:.3f},{t:.2f},{c}\n")
    write_csv(csv_path, row)
    print(json.dumps({k: row[k] for k in ("tag", "instance", "budget", "seed",
                                          "wall_s", "preproc_s", "ascent_s",
                                          "n_trials", "cost_at_budget_wall",
                                          "final_cost", "killed")}), flush=True)
    return row


def write_csv(path: Path, row: dict) -> None:
    import csv
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = list(row.keys())
    new = not path.exists()
    with open(path, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        if new:
            w.writeheader()
        w.writerow({k: ("" if row[k] is None else row[k]) for k in fields})


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("plan", help="JSON plan file")
    ap.add_argument("--only-tag", default=None)
    args = ap.parse_args()
    plan = json.loads(Path(args.plan).read_text())
    csv_path = Path(plan["csv"])
    if not csv_path.is_absolute():
        csv_path = ROOT / csv_path
    cells = plan["cells"]
    if args.only_tag:
        cells = [c for c in cells if c["tag"] == args.only_tag]
    t_start = time.monotonic()
    for i, cell in enumerate(cells):
        print(f"[{i+1}/{len(cells)}] {cell['tag']} {cell['instance']} "
              f"B={cell['budget']} seed={cell.get('seed',1)} "
              f"params={cell.get('params')}", flush=True)
        try:
            run_cell(cell, csv_path)
        except Exception as e:  # keep the sweep going, record the failure
            print(f"  FAILED: {e}", flush=True)
            row = dict(tag=cell["tag"], instance=cell["instance"], n=0,
                       budget=cell["budget"], seed=cell.get("seed", 1),
                       params=json.dumps(cell.get("params") or {}),
                       wall_s=None, killed=None, rc=None, preproc_s=None,
                       ascent_s=None, lower_bound=None, n_trials=None, tle=None,
                       first_trial_wall_s=None, min_trial_wall_s=None,
                       cost_at_budget_wall=None, cost_at_budget_legacy=None,
                       final_cost=None, verified=0, time_total_s=None,
                       cost_min=None, trials_avg=None, maxrss_kb=None,
                       error=str(e)[:200])
            write_csv(csv_path, row)
        time.sleep(0.3)  # let the machine settle between pinned runs
    print(f"done {len(cells)} cells in {time.monotonic()-t_start:.1f}s -> {csv_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
