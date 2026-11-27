"""Reference vs c4v4 fork on the tasks c4v4 targets (CVRP, VRPTW).

c4v4 claims to speed up CVRP/VRPTW without changing the search path (its
"Pen"/"cache" features) or with a changed path (its Flip feature, which
requires the one-level tree).  Its own README excludes ascent/preprocessing
from the reported speedup, which matters because our measurements show ascent
dominates TSP and is negligible for CVRP — the opposite split.

This experiment measures, at *equal trial budget*:
  * the objective reached (so a speedup that loses quality is visible), and
  * wall time per trial (the throughput the fork claims to improve).

TSP is included as a negative control: c4v4 changes nothing for symmetric TSP,
so any TSP difference is noise and tells us the measurement's noise floor.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from lkhbench.runner import Config, Experiment, manifest_entries  # noqa: E402

REFERENCE = ROOT / "vendor" / "lkh3-official" / "LKH"
C4V4 = ROOT / "vendor" / "c4v4" / "lkh3" / "LKH"

DEFAULT_SEEDS = (1, 2, 3)


def build(split: str = "dev+val", time_limit_s: float = 1800.0, runs: int = 1,
          max_trials: int = 3, seeds=DEFAULT_SEEDS) -> Experiment:
    entries = manifest_entries()
    ids = [i for i, e in entries.items() if e["split"] in (split.split("+") if split != "dev+val" else ["dev", "val"])]
    configs = [
        Config(name="reference", binary=REFERENCE, runs=runs, max_trials=max_trials),
        Config(name="c4v4", binary=C4V4, runs=runs, max_trials=max_trials),
    ]
    return Experiment(
        name=f"fork_compare_trials_{max_trials}",
        configs=configs,
        instance_ids=ids,
        seeds=list(seeds),
        time_limit_s=time_limit_s,
        split=split,
        hypothesis=("c4v4 at equal trials reaches at least the reference objective "
                    "in less wall time on CVRP/VRPTW, and shows no difference on TSP."),
        note="equal-work comparison; ascent excluded from neither side",
    )
