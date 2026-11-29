"""Shared machinery for Phase 2 experiments (B and C).

One cell = (binary, instance, seed, budget) executed serially with a warm cache,
one JSON record per cell, resumable.  Timing is the fragile part of these
experiments, so the harness:

* runs cells serially -- this machine is shared with a qemu VM and calibration
  showed 6 concurrent copies agreeing to 3% with the serial time, while a cold
  cache (newly copied problem files) inflates one run by ~15% vs the next;
* warms the cache with one unrecorded run before the first measured run;
* records the ratio of wall time to LKH's own reported time (``Time.total``),
  so a scheduling stall is visible in the data instead of hiding in it.

``PROBLEM_FILE`` is shared across the repetitions within a cell so the problem
file is read from the page cache every time except the very first.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from lkhbench.instances import Instance, evaluate_routes, read_sol, to_tsplib_nodes  # noqa: E402
from lkhbench.lkh import read_sintef_solution  # noqa: E402
from lkhbench.problems import customer_demand, describe, fleet_for  # noqa: E402
from lkhbench.runner import load_instance, manifest_entries  # noqa: E402

RUNS = ROOT / "data" / "runs"

_SOLUTION = re.compile(r"Cost = (\d+)_(\d+), Time = ([0-9.]+) sec")
_PLAIN = re.compile(r"^\* (\d+): Cost = (\d+), Time = ([0-9.]+) sec")
_TOTAL = re.compile(r"Time\.total = ([0-9.]+) sec")


def run_once(binary: Path, workdir: Path, params: dict, timeout_s: float = 7200) -> dict:
    """Execute one LKH-3 invocation; return timing and the improving-solution trace."""
    workdir.mkdir(parents=True, exist_ok=True)
    for stale in ("lkh.solution", "lkh.tour"):
        p = workdir / stale
        if p.exists():
            p.unlink()
    (workdir / "lkh.par").write_text("".join(f"{k} = {v}\n" for k, v in params.items()))
    t0 = time.monotonic()
    try:
        proc = subprocess.run([str(binary), "lkh.par"], cwd=workdir, capture_output=True,
                              text=True, timeout=timeout_s)
        out, rc = proc.stdout, proc.returncode
    except subprocess.TimeoutExpired as exc:
        out, rc = (exc.stdout or ""), -9
    wall = time.monotonic() - t0
    (workdir / "lkh.log").write_text(out if isinstance(out, str) else out.decode("utf-8", "replace"))
    trace = []
    for m in _SOLUTION.finditer(out):
        trace.append([int(m.group(1)), int(m.group(2)), float(m.group(3))])
    for m in _PLAIN.finditer(out):
        trace.append([0, int(m.group(2)), float(m.group(3))])
    total = _TOTAL.search(out)
    return {
        "wall_s": wall,
        "returncode": rc,
        "trace": trace,
        "lkh_total_s": float(total.group(1)) if total else None,
        "log": out if isinstance(out, str) else out.decode("utf-8", "replace"),
    }


def parse_contract(log: str) -> dict:
    out = {}
    for m in re.finditer(r"^# contract\.(\w+) = ([-0-9.eE]+)$", log, re.M):
        key, val = m.group(1), m.group(2)
        out[key] = float(val) if any(c in val for c in ".eE") else int(val)
    return out


def parse_timing(log: str) -> dict:
    """LKH's own phase timings, from its log."""
    out = {}
    m = re.search(r"Ascent time = ([0-9.]+) sec", log)
    if m:
        out["ascent_s"] = float(m.group(1))
    m = re.search(r"Preprocessing time = ([0-9.]+) sec", log)
    if m:
        out["preprocessing_s"] = float(m.group(1))
    m = re.search(r"CVRP = (\d+)_(\d+), Time = ([0-9.]+) sec", log)
    if m:
        out["initial_tour_penalty"], out["initial_tour_cost"] = int(m.group(1)), int(m.group(2))
        out["initial_tour_s"] = float(m.group(3))
    m = re.search(r"Lower bound = ([-0-9.]+)", log)
    if m:
        out["lower_bound"] = float(m.group(1))
    m = re.search(r"Cand\.min = (\d+), Cand\.avg = ([0-9.]+), Cand\.max = (\d+)", log)
    if m:
        out["cand_min"], out["cand_avg"], out["cand_max"] = int(m.group(1)), float(m.group(2)), int(m.group(3))
    for m in re.finditer(r"^# instr\.(\w+)\.(calls|sec) = ([-0-9.eE]+)$", log, re.M):
        key = f"instr_{m.group(1)}_{m.group(2)}"
        val = m.group(3)
        out[key] = float(val) if m.group(2) == "sec" else int(val)
    out.update({f"contract_{k}": v for k, v in parse_contract(log).items()})
    return out


@dataclass
class Cell:
    """One (build, instance, seed, budget) configuration to execute."""

    name: str
    binary: Path
    instance: str
    seed: int = 1
    max_trials: int | None = None
    time_limit_s: float = 7200
    vehicle_slack: int | None = 1      # None -> LKH's own inference; int -> K_min + slack
    extra_params: dict = field(default_factory=dict)
    workdir: Path | None = None      # None -> data/runs/<exp>/cells/<name>/s<seed>
    repeat: int = 1


def cell_dir(exp: str, cell: Cell) -> Path:
    if cell.workdir is not None:
        return cell.workdir
    return RUNS / exp / "cells" / cell.name / f"s{cell.seed}"


def run_cell(exp: str, cell: Cell, repeat: int = 0, warm: bool = True) -> dict:
    rec_path = cell_dir(exp, cell) / f"r{repeat}.json"
    if rec_path.exists():
        return json.loads(rec_path.read_text())
    inst, entry = load_instance(cell.instance)
    d = cell_dir(exp, cell)
    if d.exists():
        shutil.rmtree(d)          # never share a directory between concurrent cells
    d.mkdir(parents=True)
    problem = d / inst.source_path.name
    if not problem.exists():
        shutil.copyfile(inst.source_path, problem)
    params = {
        "PROBLEM_FILE": problem.name,
        "SINTEF_SOLUTION_FILE": f"solution_r{repeat}.sol",
        "RUNS": "1",
        "SEED": str(cell.seed),
        "TIME_LIMIT": f"{cell.time_limit_s:g}",
        "TRACE_LEVEL": "1",
    }
    if cell.max_trials is not None:
        params["MAX_TRIALS"] = str(cell.max_trials)
    k = fleet_for(inst, cell.vehicle_slack) if cell.vehicle_slack is not None else None
    if k:
        params["VEHICLES"] = str(k)
    params.update(cell.extra_params)

    if warm:
        w = d / "warm"
        run_once(cell.binary, w, dict(params, SINTEF_SOLUTION_FILE="warm.sol",
                                      TOUR_FILE="warm.tour", TIME_LIMIT="7200"))
        shutil.rmtree(w, ignore_errors=True)      # page cache stays warm; disk does not fill
    if (d / "lkh.log").exists():
        (d / "lkh.log").unlink()
    res = run_once(cell.binary, d, params)
    extra = (d / "instrumentation.log").read_text(errors="replace") \
        if (d / "instrumentation.log").exists() else ""
    timing = parse_timing(res["log"] + "\n" + extra)
    sol_path = d / params["SINTEF_SOLUTION_FILE"]
    obj = reason = routes = None
    if sol_path.exists():
        # LKH's own output format; read_sol() reads published .sol files
        routes = read_sintef_solution(sol_path)
        offset = 1 if inst.problem_type != "TSP" else 0
        routes = to_tsplib_nodes(routes, offset) if inst.problem_type != "TSP" else routes
        obj, reason = evaluate_routes(inst, routes)
    trace = res["trace"]
    final = trace[-1] if trace else [None, None, None]
    feasible_at = next((t[2] for t in trace if t[0] == 0 and inst.problem_type != "TSP"), None)
    if inst.problem_type == "TSP":
        feasible_at = final[2]
    balance = describe(inst, k)
    rec = {
        "experiment": exp,
        "cell": cell.name,
        "binary": str(cell.binary),
        "instance": cell.instance,
        "family": entry["family"],
        "n": inst.n,
        "customers": inst.n - len(inst.depots) if inst.depots else inst.n,
        "seed": cell.seed,
        "max_trials": cell.max_trials,
        "time_limit_s": cell.time_limit_s,
        "fleet": balance,
        "extra_params": cell.extra_params,
        "repeat": repeat,
        "wall_s": res["wall_s"],
        "lkh_total_s": res["lkh_total_s"],
        "schedule_ratio": (res["wall_s"] / res["lkh_total_s"]) if res["lkh_total_s"] else None,
        "returncode": res["returncode"],
        "final_penalty": final[0],
        "final_cost": final[1],
        "verifier_cost": obj,
        "verifier_reason": reason,
        "feasible": reason == "",
        "gap_pct": ((obj - float(entry["bks"])) / float(entry["bks"]) * 100.0)
        if reason == "" and obj is not None else None,
        "trace": trace,
        "first_feasible_s": feasible_at,
        "timing": timing,
        "finished_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
    }
    tmp = rec_path.with_suffix(".tmp")
    tmp.write_text(json.dumps(rec, indent=1) + "\n")
    tmp.replace(rec_path)
    return rec


def run_experiment(name: str, cells: list[Cell], repeats: int = 1, progress: bool = True) -> list[dict]:
    """Run every (cell, repeat) serially; resumable at cell level."""
    out = []
    total = len(cells) * repeats
    for i, cell in enumerate(cells):
        for r in range(repeats):
            rec = run_cell(name, cell, r)
            out.append(rec)
            if progress:
                print(f"[{i * repeats + r + 1}/{total}] {cell.name} r{r}: "
                      f"pen=({rec['final_penalty']},{rec['final_cost']}) "
                      f"wall={rec['wall_s']:.1f}s sched={rec['schedule_ratio'] or 0:.3f}",
                      flush=True)
    return out


def build_from_manifest(name: str, repo: Path | None = None) -> Path:
    """Binary path for a control build, checked against vendor/builds/manifest.json."""
    manifest = json.loads((ROOT / "vendor" / "builds" / "manifest.json").read_text())
    if name not in manifest:
        raise SystemExit(f"unknown build {name!r}; have {sorted(manifest)}")
    return ROOT / manifest[name]["binary"]


def routing_instances(split: tuple[str, ...] = ("dev", "val")) -> list[str]:
    return [i for i, e in manifest_entries().items()
            if e["family"] in ("CVRP", "VRPTW") and e["split"] in split]


def published_routes(instance: str) -> list[list[int]]:
    inst, entry = load_instance(instance)
    routes, _ = read_sol(ROOT / entry["files"]["solution"])
    return to_tsplib_nodes(routes, 1)


def total_demand(inst: Instance) -> int:
    return customer_demand(inst)
