#!/usr/bin/env python3
"""Measure where LKH-3 spends its time, per module, family and size.

Method
------
For each (instance, family) cell we run the reference build and the
instrumented build with identical parameters, and record:

  * LKH's own timers from its log (`Ascent time`, `Preprocessing time`,
    `Time.total`, trial count) — authoritative for the coarse split;
  * the instrumented module timers from stderr — the finer split
    (ascent / candidates / initial tour / local search / penalty / merge);
  * wall time of both builds, which gives the **instrumentation overhead**.

The instrumented build is validated to reproduce the reference search exactly
(`tests/test_instrumentation.py`), so its timing can be attributed to modules;
the overhead figure says how much that attribution costs.

Output: data/analysis/profiling.json + a Markdown table for the report.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from lkhbench.runner import load_instance, manifest_entries  # noqa: E402

REF = ROOT / "vendor" / "lkh3-official" / "LKH"
INST = ROOT / "vendor" / "lkh3-instrumented" / "LKH"
OUT = ROOT / "data" / "analysis" / "profiling.json"


def load_average() -> float | None:
    try:
        return float(Path("/proc/loadavg").read_text().split()[0])
    except Exception:
        return None


def run(binary: Path, inst_path: Path, workdir: Path, max_trials: int, seed: int,
        time_limit: float) -> dict:
    workdir.mkdir(parents=True, exist_ok=True)
    import shutil

    shutil.copyfile(inst_path, workdir / inst_path.name)
    (workdir / "p.par").write_text(
        f"PROBLEM_FILE = {inst_path.name}\nRUNS = 1\nMAX_TRIALS = {max_trials}\n"
        f"SEED = {seed}\nTIME_LIMIT = {time_limit:g}\nTRACE_LEVEL = 1\n"
    )
    t0 = time.monotonic()
    proc = subprocess.run([str(binary), "p.par"], cwd=workdir, capture_output=True,
                          text=True, timeout=time_limit + 300)
    wall = time.monotonic() - t0
    out, err = proc.stdout, proc.stderr
    (workdir / "log.txt").write_text(out + "\n--- stderr ---\n" + err)

    def num(pattern: str, text: str = out) -> float | None:
        m = re.search(pattern, text)
        return float(m.group(1)) if m else None

    rec = {
        "wall_s": wall,
        # wall time is only comparable when the machine is otherwise idle;
        # concurrent LKH runs were observed to change realised results once a
        # TIME_LIMIT cut-off is in play, so the load is recorded per cell.
        "loadavg_at_end": load_average(),
        "ascent_s": num(r"Ascent time = ([0-9.]+)", out),
        "preprocess_s": num(r"Preprocessing time = ([0-9.]+)", out),
        "total_s": num(r"Time\.total = ([0-9.]+)", out),
        "trials": num(r"Trials\.avg = ([0-9.]+)", out),
        "cost": num(r"Cost\.min = (\d+)", out),
        "lower_bound": num(r"Lower bound = ([0-9.]+)", out),
    }
    modules = {}
    for key in ("ascent", "candidates", "initial_tour", "local_search", "penalty", "merge"):
        modules[key] = {
            "calls": num(rf"instr\.{key}\.calls = (\d+)", err),
            "sec": num(rf"instr\.{key}\.sec = ([0-9.]+)", err),
        }
    rec["modules"] = modules if any(v["sec"] is not None for v in modules.values()) else None
    rec["penalty_share_in_ls"] = num(r"instr\.penalty_share_in_local_search = ([0-9.]+)", err)
    return rec


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-trials", type=int, default=50)
    ap.add_argument("--time-limit", type=float, default=300)
    ap.add_argument("--only", nargs="*", default=None)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--max-load", type=float, default=1.5,
                    help="refuse to start a cell when the 1-min load average exceeds this")
    args = ap.parse_args()

    entries = manifest_entries()
    ids = args.only or list(entries)
    results: dict[str, dict] = {}
    if OUT.exists():
        results = json.loads(OUT.read_text())

    for iid in ids:
        la = load_average()
        if la is not None and la > args.max_load:
            print(f"aborting: load average {la:.2f} > {args.max_load}; timing would be "
                  f"contaminated by other work on this machine", file=sys.stderr)
            return 2
        e = entries[iid]
        inst_path = ROOT / e["files"]["instance"]
        print(f"== {iid}", end="", flush=True)
        cell = {}
        for label, binary, sub in (("reference", REF, "ref"), ("instrumented", INST, "instr")):
            if not binary.exists():
                print(f"\n  {label}: MISSING {binary}", file=sys.stderr)
                continue
            cell[label] = run(binary, inst_path, ROOT / "data" / "analysis" / "runs" / iid / sub,
                              args.max_trials, args.seed, args.time_limit)
            print(f" [{label} {cell[label]['wall_s']:.1f}s]", end="", flush=True)
        if "reference" in cell and "instrumented" in cell:
            r, i = cell["reference"], cell["instrumented"]
            cell["overhead_pct"] = (i["wall_s"] - r["wall_s"]) / r["wall_s"] * 100
            cell["same_trajectory"] = (r["cost"], r["trials"]) == (i["cost"], i["trials"])
        cell["family"] = e["family"]
        cell["level"] = e["level"]
        cell["n"] = e.get("n_nodes") or _count_nodes(inst_path)
        results[iid] = cell
        r = cell.get("reference", {})
        print(f" -> total {r.get('total_s')}s ascent {r.get('ascent_s')}s "
              f"trials {r.get('trials')} cost {r.get('cost')} "
              f"overhead {cell.get('overhead_pct', 0):.1f}% "
              f"same={cell.get('same_trajectory')}")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(results, indent=2) + "\n")
    print(f"\nwrote {OUT}")
    return 0


def _count_nodes(path: Path) -> int:
    for line in path.read_text(errors="replace").splitlines():
        if line.upper().startswith("DIMENSION"):
            return int(re.sub(r"\D", "", line.split(":")[1] if ":" in line else line) or 0)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
