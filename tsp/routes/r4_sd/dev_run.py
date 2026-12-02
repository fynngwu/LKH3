#!/usr/bin/env python3
"""Dev-only paired probe for route SD (NOT evidence until re-run on the queue).

Cells: {(instance, budget)} x seeds x {lkh_alpha, lkh_quadrant, ga_eax_top1,
ga_eax_mixed, ga_kick}, interleaved A,B,A,B by config within each seed.

    .venv/bin/python tsp/routes/r4_sd/dev_run.py [--budgets 10] [--seeds 1,2]
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from tsp.harness import run_lkh, run_external  # noqa: E402

INST = {
    "pr2392": ROOT / "data/raw/tsplib/instances/pr2392.tsp",
    "fl1400": ROOT / "data/raw/tsplib/instances/fl1400.tsp",
    "d1291": ROOT / "data/raw/tsplib/instances/d1291.tsp",
    "nrw1379": ROOT / "data/raw/tsplib/instances/nrw1379.tsp",
    "pr1002": ROOT / "data/raw/tsplib/instances/pr1002.tsp",
}
GA = f"{ROOT}/tsp/routes/r4_sd/sd_ga.py"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--instances", default="pr2392,fl1400,d1291")
    ap.add_argument("--budgets", default="10")
    ap.add_argument("--seeds", default="1,2")
    ap.add_argument("--configs", default="alpha,quad,eax_top1,eax_mixed,kick")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    rows = []
    for name in a.instances.split(","):
        for b in [float(x) for x in a.budgets.split(",")]:
            for s in [int(x) for x in a.seeds.split(",")]:
                for cfg in a.configs.split(","):
                    try:
                        if cfg == "alpha":
                            r = run_lkh(INST[name], b, s, solver="sd_dev_alpha")
                        elif cfg == "quad":
                            r = run_lkh(INST[name], b, s, solver="sd_dev_quad",
                                        extra_params={"CANDIDATE_SET_TYPE": "QUADRANT"})
                        else:
                            mode, eset = "eax", "top1"
                            if cfg == "eax_mixed":
                                eset = "mixed"
                            elif cfg == "kick":
                                mode, eset = "kick", "top1"
                            r = run_external(
                                INST[name], b, s, solver=f"sd_dev_{cfg}",
                                cmd_template=f"{ROOT}/.venv/bin/python {GA} --mode {mode} --eset {eset}",
                                extra={"mode": mode, "eset": eset})
                        rows.append({"instance": name, "budget": b, "seed": s,
                                     "config": cfg, "cab": r.cost_at_budget,
                                     "final": r.final_cost, "status": r.status,
                                     "wall": r.wall_s})
                        print(f"{name:9s} {b:5.1f} s{s} {cfg:10s} cab={r.cost_at_budget} "
                              f"final={r.final_cost} {r.status}", flush=True)
                    except Exception as e:  # keep the sweep alive
                        print(f"{name} {b} {s} {cfg} EXC {e}", flush=True)
                        rows.append({"instance": name, "budget": b, "seed": s,
                                     "config": cfg, "error": str(e)})
    out = Path(a.out or ROOT / "tsp/routes/r4_sd/data/dev_probe.json")
    out.write_text(json.dumps(rows, indent=1))
    print("wrote", out)


if __name__ == "__main__":
    main()
