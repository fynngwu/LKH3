#!/usr/bin/env python3
"""R6 equal-wall-budget experiment driver.

Budget model (verified from LKH sources):
  * LKH TIME_LIMIT is measured in CPU seconds (getrusage user time) and only the
    trial loop (FindTour) counts against it; preprocessing is not counted.
  * CORRECTED 2026-12-01 (verifier audit): StartTime is set in LKHmain.c BEFORE
    ReadProblem/CreateCandidateSet, so TIME_LIMIT INCLUDES preprocessing and is
    only checked between trials. The earlier rule
        TIME_LIMIT = B - preproc(variant, instance)
    was WRONG: it double-counted preprocessing and is removed. The only valid
    equal-budget setting is TIME_LIMIT = B for every variant; total CPU+wall is
    measured with wait4 and preprocessing is charged inside B. Any results
    produced earlier with budget_mode='equal_cpu' are INVALID (none are cited).

Variants (built on LKH's documented I/O hooks; semantics verified in
control_roundtrip.py):
  D            default LKH
  N            SUBGRADIENT=NO (Pi=0 -> plain alpha-nearness candidates)
  Q            CANDIDATE_SET_TYPE=QUADRANT (geometric candidates, no ascent)
  O<tag>       injection: PI_FILE=pi, CANDIDATE_FILE=cand (skips ascent; oracle)
"""
from __future__ import annotations

import argparse
import fcntl
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C

PROBE2 = C.RUNS / "probe2"
EXP = C.RUNS / "exp"
RESULTS = EXP / "results.jsonl"


def probe_preproc(instance: str, variant: str, default: float | None = None) -> float | None:
    """preprocessing seconds measured by probe2 for (instance, variant)."""
    p = PROBE2 / f"{instance}_{variant}" / "probe.json"
    if p.exists():
        return json.loads(p.read_text()).get("preproc")
    return default


def parse_variants(spec: str) -> list[str]:
    return [v for v in spec.split(",") if v]


def build_params(inst_name: str, variant: str, budget: float, seed: int,
                 extra: dict | None = None) -> tuple[dict, float]:
    """Return (lkh params, assumed preproc seconds).  The returned preproc value is
    diagnostic only: it is NOT subtracted from TIME_LIMIT (invalid, see docstring)."""
    base = {"PROBLEM_FILE": str(C.inst_path(inst_name)),
            "RUNS": "1", "SEED": str(seed), "TRACE_LEVEL": "1"}
    pre = 0.1
    if variant == "D":
        pre = probe_preproc(inst_name, "default") or 2.0
    elif variant == "N":
        base["SUBGRADIENT"] = "NO"
        pre = probe_preproc(inst_name, "nosub") or 1.0
    elif variant == "Q":
        base["CANDIDATE_SET_TYPE"] = "QUADRANT"
        pre = probe_preproc(inst_name, "quadrant") or 0.5
    elif variant.startswith("P"):
        # cheap partial ascent, e.g. P100 / P250
        base["INITIAL_PERIOD"] = variant[1:]
        base.setdefault("CANDIDATE_FILE", None)  # keep default
        pre = probe_preproc(inst_name, "period" + variant[1:]) or 1.0
    elif variant.startswith("O"):
        # O<feature-tag>: oracle injection with files produced by probe2 'default'.
        d = PROBE2 / f"{inst_name}_default"
        base["PI_FILE"] = str(d / "pi.txt")
        base["CANDIDATE_FILE"] = str(d / "cand.txt")
        pre = 0.12
        tag = variant[1:]
        if tag == "pi0":
            base["CANDIDATE_SET_TYPE"] = "QUADRANT"  # Pi=0 injection path
        if tag in ("q", "quadrant"):
            base["CANDIDATE_SET_TYPE"] = "QUADRANT"
    else:
        raise SystemExit(f"unknown variant {variant}")
    base.update(extra or {})
    return base, pre


def append_result(row: dict) -> None:
    RESULTS.parent.mkdir(parents=True, exist_ok=True)
    with open(RESULTS, "a") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        f.write(json.dumps(row) + "\n")
        f.flush()
        fcntl.flock(f, fcntl.LOCK_UN)


def run_cell(inst_name: str, variant: str, budget: float, seed: int, cpu: int,
             budget_mode: str = "equal_cpu", extra: dict | None = None,
             tag_extra: str = "") -> dict:
    params, pre = build_params(inst_name, variant, budget, seed, extra)
    if budget_mode != "trial":
        raise SystemExit("budget_mode='equal_cpu' is INVALID (verifier FAIL 2026-12-01): "
                         "LKH TIME_LIMIT includes preprocessing; use TIME_LIMIT=B "
                         "(budget_mode='trial') and charge preprocessing inside B.")
    tlimit = budget
    params["TIME_LIMIT"] = f"{tlimit:g}"
    out = EXP / "cells" / inst_name / f"B{budget:g}" / f"{variant}{tag_extra}_s{seed}"
    params["OUTPUT_TOUR_FILE"] = str(out / "best.tour")
    rec = C.run_lkh(params, out, cpu=cpu, wall_timeout=3 * budget + 60,
                    tag=variant)
    row = dict(instance=inst_name, variant=variant, budget=budget, seed=seed,
               budget_mode=budget_mode, preproc_assumed=pre, time_limit=tlimit,
               preproc_measured=rec.get("preproc_time"), cpu_s=rec.get("cpu_s"),
               wall_s=rec.get("wall_s"), final_cost=rec.get("final_cost"),
               verified=rec.get("verified"), best_cost_min=rec.get("best_cost_min"),
               events=rec.get("events"), trials=rec.get("trials_avg"),
               lower_bound=rec.get("lower_bound"),
               ascent_bestw=rec.get("ascent_bestw"),
               time_limit_exceeded=rec.get("time_limit_exceeded"),
               killed=rec.get("killed"), returncode=rec.get("returncode"),
               out_dir=str(out), extra=tag_extra)
    append_result(row)
    summary = {k: row[k] for k in ("instance", "variant", "seed", "final_cost",
                                   "cpu_s", "preproc_measured", "trials",
                                   "time_limit", "budget")}
    print(json.dumps(summary), flush=True)
    return row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--instance", required=True)
    ap.add_argument("--budget", type=float, required=True)
    ap.add_argument("--seeds", default="1")
    ap.add_argument("--variants", required=True)
    ap.add_argument("--cpu", type=int, default=21)
    ap.add_argument("--budget-mode", default="trial",
                    choices=["trial"])
    ap.add_argument("--tag-extra", default="")
    args = ap.parse_args()
    for seed in [int(x) for x in args.seeds.split(",")]:
        for variant in parse_variants(args.variants):
            run_cell(args.instance, variant, args.budget, seed, args.cpu,
                     budget_mode=args.budget_mode, tag_extra=args.tag_extra)


if __name__ == "__main__":
    main()
