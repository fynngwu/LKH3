"""Baseline experiment: how well and how fast does stock LKH-3 do?

Hypothesis (pre-registered): under a fixed wall-clock budget, LKH-3's solution
quality degrades with instance size faster on constraint-bound families
(CVRP > VRPTW > TSP), because CVRP/VRPTW spend search effort on penalty
violations that TSP does not have.

Design choices that make the numbers comparable:
  * **two budget types**, because they answer different questions:
    - ``time``: fixed ``TIME_LIMIT`` — "what do I get in T seconds?" This is the
      practical question, but LKH checks the limit only between trials, so the
      realised wall time overshoots (observed: 20 s target -> 25-33 s);
    - ``trials``: fixed ``MAX_TRIALS`` — equal *work*, the fair way to compare
      solver variants (per-trial cost is what a speedup changes).
    Both are recorded; neither is presented as the other;
  * `RUNS = 1` with LKH's own trial policy (``MAX_TRIALS = Dimension`` by
    default) — we measure the baseline, not a tuned variant;
  * several seeds, so feasibility rates are not a single draw;
  * dev and val instances only (the frozen test split is for the report).
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from lkhbench.runner import Config, Experiment, manifest_entries  # noqa: E402

LKH = ROOT / "vendor" / "lkh3-official" / "LKH"

DEFAULT_TIME_LIMIT_S = 60.0
DEFAULT_SEEDS = (1, 2, 3)


def build(split: str = "dev+val", time_limit_s: float = DEFAULT_TIME_LIMIT_S,
          runs: int = 1, seeds=DEFAULT_SEEDS, max_trials: int | None = None) -> Experiment:
    entries = manifest_entries()
    if split == "dev+val":
        ids = [i for i, e in entries.items() if e["split"] in ("dev", "val")]
        declared_split = "dev+val"
    else:
        ids = [i for i, e in entries.items() if e["split"] == split]
        declared_split = split
    budget_kind = "trials" if max_trials else "time"
    cfg = Config(name="lkh3-default", binary=LKH, runs=runs, max_trials=max_trials,
                 note="stock parameters")
    return Experiment(
        name=f"baseline_{budget_kind}_{max_trials if max_trials else f'{time_limit_s:g}s'}",
        configs=[cfg],
        instance_ids=ids,
        seeds=list(seeds),
        time_limit_s=time_limit_s,
        split=declared_split,
        hypothesis=("At a fixed budget, quality relative to the best known "
                    "degrades faster with size on CVRP/VRPTW than on TSP."),
        note=f"stock LKH-3, RUNS={runs}, budget={'%d trials' % max_trials if max_trials else '%.0f s' % time_limit_s}",
    )
