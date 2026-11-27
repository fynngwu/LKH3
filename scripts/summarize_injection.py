#!/usr/bin/env python3
"""Summarise an injection experiment: per (arm, ratio) feasible-cost and excess.

Reports, for each instance:
  * mean cost over feasible runs (lower is better), and
  * mean excess (constraint violation) — for CVRP a run can be infeasible,
    so the excess is reported separately rather than merged into cost.
"""
from __future__ import annotations

import argparse
import json
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", default="injection")
    args = ap.parse_args()
    data = json.loads((ROOT / "data" / "runs" / args.run / "results.json").read_text())
    by_inst: dict[str, dict[tuple[str, float], list[dict]]] = {}
    for v in data.values():
        by_inst.setdefault(v["instance"], {}).setdefault((v["arm"], float(v["ratio"])), []).append(v)

    print(f"{'instance':20s} {'arm':7s} {'ratio':>5s} {'n':>3s} {'mean_excess':>11s} {'mean_cost':>12s} {'injected':>9s}")
    for iid, groups in sorted(by_inst.items()):
        base = None
        for key in sorted(groups, key=lambda k: (k[0] != "none", k[0], k[1])):
            vs = groups[key]
            pen = [v["penalty"] for v in vs if v["penalty"] is not None]
            feas = [v["cost"] for v in vs if v["penalty"] == 0 and v["cost"] is not None]
            inj = [v.get("injected_edges") for v in vs if v.get("injected_edges")]
            mc = statistics.mean(feas) if feas else float("nan")
            if key == ("none", 0.0):
                base = mc
            delta = f" ({mc - base:+.0f})" if base is not None and feas else ""
            print(f"{iid:20s} {key[0]:7s} {key[1]:5.2f} {len(vs):3d} "
                  f"{(statistics.mean(pen) if pen else -1):11.1f} {mc:12.1f}{delta:>12s} "
                  f"{(int(max(inj)) if inj else 0):9d}")
        print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
