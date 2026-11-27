"""Tests for the experiment runner: resumability, provenance, frozen-test guard.

The runner is the measuring instrument for every number in the report, so these
tests pin its *contract* rather than its internals:
  * a cell, once written, is not recomputed on re-run (interruptibility);
  * every run directory is self-describing (params + env + log + solution);
  * the frozen test split cannot be touched by accident;
  * summaries compute gap only over feasible runs (an infeasible run has no gap).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from lkhbench.runner import (  # noqa: E402
    Config,
    Experiment,
    cell_path,
    collect,
    run_experiment,
    summarize,
    write_csv,
)

LKH = ROOT / "vendor" / "lkh3-official" / "LKH"
pytestmark = pytest.mark.skipif(not LKH.exists(), reason="reference LKH-3 not built")


def _cfg(name="default") -> Config:
    return Config(name=name, binary=LKH, runs=1, max_trials=5)


def test_cells_are_written_and_not_recomputed(tmp_path):
    exp = Experiment(
        name="t_resume", configs=[_cfg()], instance_ids=["TSP-eil101"],
        seeds=[1, 2], time_limit_s=60, split="dev",
    )
    d = run_experiment(exp, max_workers=1, runs_dir=tmp_path)
    first = {p.name: p.stat().st_mtime_ns for p in (d / "cells").glob("*.json")}
    assert len(first) == 2
    # re-running must skip both cells
    run_experiment(exp, max_workers=1, runs_dir=tmp_path)
    second = {p.name: p.stat().st_mtime_ns for p in (d / "cells").glob("*.json")}
    assert first == second


def test_run_directory_is_self_describing(tmp_path):
    exp = Experiment(
        name="t_prov", configs=[_cfg("prov")], instance_ids=["TSP-eil101"],
        seeds=[3], time_limit_s=60, split="dev",
    )
    d = run_experiment(exp, max_workers=1, runs_dir=tmp_path)
    rec = json.loads(next((d / "cells").glob("*.json")).read_text())
    rundir = Path(rec["run_dir"])
    if not rundir.is_absolute():
        rundir = ROOT / rundir
    for fname in ("lkh.par", "lkh.log", "lkh.tour", "eil101.tsp"):
        assert (rundir / fname).exists(), f"{fname} missing from run directory"
    par = (rundir / "lkh.par").read_text()
    assert "SEED = 3" in par and "TIME_LIMIT = 60" in par and "MAX_TRIALS = 5" in par
    env = json.loads((d / "environment.json").read_text())
    assert env["per_config"]["prov"]["lkh_binary_md5"]
    assert rec["objective"] is not None
    assert rec["feasible"] is True


def test_frozen_test_split_is_refused_unless_explicit(tmp_path):
    exp = Experiment(
        name="t_frozen", configs=[_cfg()], instance_ids=["TSP-fnl4461"],
        seeds=[1], time_limit_s=60, split="dev",
    )
    with pytest.raises(SystemExit):
        run_experiment(exp, max_workers=1, runs_dir=tmp_path)


def test_summary_gap_uses_only_feasible_runs():
    rows = [
        {"config": "a", "instance": "X", "family": "CVRP", "level": "small", "n": 101,
         "feasible": True, "gap_pct": 1.0, "wall_s": 5.0, "lkh_penalty": 0},
        {"config": "a", "instance": "X", "family": "CVRP", "level": "small", "n": 101,
         "feasible": False, "gap_pct": None, "wall_s": 5.0, "lkh_penalty": 40},
    ]
    s = summarize(rows)[0]
    assert s["feasibility_rate"] == 0.5
    assert s["mean_gap_pct"] == 1.0          # not diluted by the infeasible run
    assert s["best_gap_pct"] == 1.0


def test_csv_contains_one_row_per_cell(tmp_path):
    rows = [{"experiment": "e", "config": "a", "instance": "X", "family": "TSP",
             "level": "small", "n": 10, "seed": 1, "time_limit_s": 1, "objective": 5,
             "feasible": True, "gap_pct": 0.0, "lkh_penalty": 0, "wall_s": 1,
             "timed_out": False, "n_routes": 1, "verifier_agrees": True}]
    p = tmp_path / "out.csv"
    write_csv(rows, p)
    lines = p.read_text().strip().splitlines()
    assert lines[0].startswith("experiment,config,instance")
    assert len(lines) == 2
