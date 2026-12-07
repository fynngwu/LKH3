#!/usr/bin/env python3
"""Calibrate the LKH 0.85 wall-budget compensation.

The campaign gives LKH 85 % of the wall budget because LKH's own clock is CPU
time (user+sys).  This script reruns a 20-instance subset with LKH at 100 % of
the nominal budget and compares the verified cost with the committed 85 %
cells.  The difference is the direction and size of the compensation, not a new
performance claim.

Usage:
    .venv/bin/python tsp/routes/r8_m2/calibrate_budget.py --workers 10
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import json
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from tsp.routes.r8_common.runner import run_eax_restart, run_lkh  # noqa: E402

INST = ROOT / "data" / "raw" / "suffering" / "Suffering_TSP" / "INSTANCES"
OUT = ROOT / "tsp" / "routes" / "r8_m2" / "data" / "calibration"
CAMPAIGN = ROOT / "tsp" / "routes" / "r8_m2" / "data" / "campaign.jsonl"
OPTIMA = ROOT / "research" / "routes" / "R8M2" / "optima.json"
REPORT = ROOT / "research" / "routes" / "R8M2" / "budget_calibration.md"


def one(name: str, seed: int, core: int, arm: str) -> dict:
    if arm == "eax":
        cell = run_eax_restart(INST / f"{name}.tsp", 10.0, seed, OUT,
                               core=core, fraction=0.85)
    else:
        cell = run_lkh(INST / f"{name}.tsp", 10.0, seed, "lkh3-full", OUT,
                       core=core, runs=10000, fraction=1.0, timeout_extra=2.0)
    d = cell.to_dict()
    d["instance"] = name
    d["solver"] = "eax-restart-85" if arm == "eax" else "lkh3-full"
    return d


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=10)
    ap.add_argument("--arm", choices=["lkh", "eax"], default="lkh")
    args = ap.parse_args()
    global OUT, REPORT
    if args.arm == "eax":
        OUT = ROOT / "tsp" / "routes" / "r8_m2" / "data" / "calibration_eax"
        REPORT = ROOT / "research" / "routes" / "R8M2" / "budget_calibration_eax.md"
    OUT.mkdir(parents=True, exist_ok=True)
    opt = json.loads(OPTIMA.read_text())["instances"]

    # 5 both-hard + 5 lkh-hard + 5 eax-hard + 5 easy, from the committed 10 s
    # classification.
    cls = json.loads((ROOT / "research/routes/R8M2/classification_10s.json").read_text())
    inst = cls["instances"]
    both = sorted(n for n, r in inst.items() if r["category"] == "both-hard")
    lkh_hard = sorted(n for n, r in inst.items() if r["category"] == "lkh-hard/eax-easy")
    eax_hard = sorted(n for n, r in inst.items() if r["category"] == "eax-hard/lkh-easy")
    easy = sorted(n for n, r in inst.items() if r["category"] == "both-easy")
    names = both + lkh_hard[:5] + eax_hard[:5] + easy[:5]

    jobs = [(n, s) for n in names for s in (1, 2, 3, 4, 5)]
    rows = []
    with cf.ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs = [ex.submit(one, n, s, 8 + (i % 16), args.arm)
                for i, (n, s) in enumerate(jobs)]
        for f in cf.as_completed(futs):
            rows.append(f.result())
    (OUT / "calibration.jsonl").write_text(
        "\n".join(json.dumps(r, sort_keys=True) for r in rows) + "\n")

    # Compare with the committed 85 % cells.
    base = {}
    for line in CAMPAIGN.read_text().splitlines():
        r = json.loads(line)
        base_solver = "eax-restart" if args.arm == "eax" else "lkh3-multi"
        if r["solver"] == base_solver and float(r["budget"]) == 10.0:
            base[(r["instance"], r["seed"])] = r
    pairs = []
    for r in rows:
        b = base.get((r["instance"], r["seed"]))
        if not b or not r.get("verified_cost") or not b.get("verified_cost"):
            continue
        o = opt[r["instance"]]["optimum"]
        pairs.append((r["instance"], r["seed"],
                      100 * (b["verified_cost"] - o) / o,
                      100 * (r["verified_cost"] - o) / o))
    better = sum(1 for _, _, a, b in pairs if b < a)
    worse = sum(1 for _, _, a, b in pairs if b > a)
    equal = len(pairs) - better - worse
    deltas = [b - a for _, _, a, b in pairs]
    arm_name = "GA-EAX-restart" if args.arm == "eax" else "LKH-3 multi"
    lines = [
        f"# {arm_name} 85 % budget calibration",
        "",
        f"`{arm_name}` on 20 instances × 5 seeds, 10 s nominal.  `0.85B` is the",
        "same arm at 8.5 s; `1.00B` is the committed campaign cell.  Both are",
        "verified costs; the comparison isolates the compensation, not a new",
        "algorithm.",
        "",
        f"* paired cells: {len(pairs)}",
        f"* 1.00B better: **{better}**; equal: **{equal}**; worse: **{worse}**",
        f"* median gap change (1.00B − 0.85B): **{statistics.median(deltas):+.5f} pp**",
        f"* mean gap change: {statistics.mean(deltas):+.5f} pp",
        "",
        "| instance | seed | gap 0.85B % | gap 1.00B % | delta pp |",
        "|---|---:|---:|---:|---:|",
    ]
    for n, s, a, b in sorted(pairs):
        lines.append(f"| {n} | {s} | {a:.5f} | {b:.5f} | {b-a:+.5f} |")
    REPORT.write_text("\n".join(lines) + "\n")
    print("\n".join(lines[:12]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
