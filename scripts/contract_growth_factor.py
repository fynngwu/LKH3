#!/usr/bin/env python3
"""Experiment B, follow-up: how the constraint-checking share grows with n.

The instrumented build can only be trusted for a *share* if the same cell is run
under both builds on the same machine state, so this script measures, per CVRP
instance, at one trial and one seed, warm cache, back to back:

    origin     the uninstrumented Phase-2 build                (wall time)
    instr      reference tree + module timers + contract counters
               (penalty seconds, route walks, accept/reject counts)

and reports  penalty share = penalty_s / local_search_s  together with the
counts.  It is a 6-cell run (seconds to a few minutes at n <= 513), not a
benchmark.

usage: python scripts/contract_growth_factor.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, "src")

from experiments.harness import RUNS, Cell, build_from_manifest, run_cell  # noqa: E402
from lkhbench.problems import DEFAULT_SLACK_FRACTION  # noqa: E402

INSTANCES = ["CVRP-X-n101-k25", "CVRP-X-n513-k21"]
EXP = "phase2_b_contract_stability"


def main() -> int:
    origin = build_from_manifest("origin")
    instr = ROOT / "vendor" / "lkh3-instrumented" / "LKH"
    out = {}
    for iid in INSTANCES:
        for build, binary in (("origin", origin), ("instr", instr)):
            cell = Cell(name=f"{build}|{iid}", binary=binary, instance=iid, max_trials=1,
                        vehicle_slack=DEFAULT_SLACK_FRACTION,
                        workdir=RUNS / EXP / "cells" / f"{build}|{iid}" / "s1")
            rec = run_cell(EXP, cell)
            out.setdefault(iid, {})[build] = rec
            t = rec["timing"]
            print(f"{iid:16s} {build:6s} wall={rec['wall_s']:7.1f}s "
                  f"penalty={t.get('instr_penalty_sec', 0):7.2f}s "
                  f"LS={t.get('instr_local_search_sec', rec['wall_s']):7.2f}s "
                  f"calls={t.get('contract_calls', 0):>10,} "
                  f"accepted={t.get('contract_accepted', 0):>5,} "
                  f"early={t.get('contract_early_exit', 0)}", flush=True)
    (RUNS / EXP / "summary.json").write_text(json.dumps(out, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
