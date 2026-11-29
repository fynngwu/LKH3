#!/usr/bin/env python3
"""Experiment A, attribution: what the ascent's time is spent in.

`Ascent()` streams the data through `Minimum1TreeCost`; the counters in
`lkhinstr` see only the outer call.  This runs the gprof build of the reference
tree (scripts/build_profiled.py --which gprof) on a handful of instances at a
5-trial budget, where preprocessing dominates the wall time, and writes the
flat profile next to the log.

Why it matters: if the profile is dominated by the spanning-tree construction
itself, a cheaper candidate construction does not help and the preprocessing
cost lives in the structure of the subgradient phase, not in candidate
generation.  Measured numbers go to data/analysis/phase2_gprof/<instance>/.

usage: python scripts/gprof_preprocessing.py [--instances pr2392 brd14051]
"""
from __future__ import annotations

import argparse
import re
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GP = ROOT / "vendor" / "lkh3-profiled-gprof" / "LKH"
OUT = ROOT / "data" / "analysis" / "phase2_gprof"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--instances", nargs="*", default=["pr2392", "brd14051"])
    ap.add_argument("--trials", type=int, default=5)
    args = ap.parse_args()
    if not GP.exists():
        raise SystemExit("gprof build missing: python scripts/build_profiled.py --which gprof")
    for name in args.instances:
        src = ROOT / "data" / "raw" / "instances" / f"TSP-{name}" / f"{name}.tsp"
        d = OUT / name
        d.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, d / f"{name}.tsp")
        (d / "lkh.par").write_text("\n".join([
            f"PROBLEM_FILE = {name}.tsp", "RUNS = 1", f"MAX_TRIALS = {args.trials}",
            "SEED = 1", "TIME_LIMIT = 3600", "TRACE_LEVEL = 1"]) + "\n")
        proc = subprocess.run([str(GP), "lkh.par"], cwd=d, capture_output=True, text=True)
        (d / "lkh.log").write_text(proc.stdout)
        prof = subprocess.run(["gprof", "-b", "-p", str(GP), "gmon.out"], cwd=d,
                              capture_output=True, text=True).stdout
        (d / "flat_profile.txt").write_text(prof)
        m = re.search(r"Preprocessing time = ([0-9.]+)", proc.stdout)
        print(f"{name}: preprocessing {m.group(1) if m else '?'} s")
        for line in prof.splitlines()[5:11]:
            print("   ", line.strip())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
