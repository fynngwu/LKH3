"""Exhaustive 2^6 factorial at a fixed budget: the exact attribution game.

One game evaluation v(S) = mean over cells of the mean relative gap (ppm) of the
configuration with the components in S switched on.  64 coalitions -> exact
Shapley values, exact pairwise interactions, and a ground truth against which the
sampling estimators (which the 10 s pass has to use) can be scored.

Interleaved: within each instance, all 64 configurations run consecutively in a
fixed pseudo-random order (bench.run_design).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bench import DATA, run_design  # noqa: E402
from components import COMPONENT_ORDER, config_from_bits  # noqa: E402

DEV = ["pr1002", "d1291", "nrw1379", "fl1400", "d1655", "pr2392"]

if __name__ == "__main__":
    budget = float(sys.argv[1]) if len(sys.argv) > 1 else 2.0
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    insts = sys.argv[3:] or DEV
    configs = []
    for b in range(1 << len(COMPONENT_ORDER)):
        bits = format(b, f"0{len(COMPONENT_ORDER)}b")
        _, params = config_from_bits(bits)
        # protocol fix: MAX_TRIALS defaults to Dimension (ReadProblem.c:504-505),
        # so short runs exit before the time limit (pr1002: 1002 trials in 0.24 s).
        # Every configuration gets the same non-binding cap -> the wall budget is
        # the operative budget in every cell.
        params = dict(params, MAX_TRIALS=10000000)
        configs.append((bits, params))
    cells = [(i, seed) for i in insts]
    run_design(cells, budget, configs, DATA / f"exhaustive_b{budget:g}_s{seed}")
