#!/usr/bin/env python3
"""Oracle candidate-edge injection — the Phase 1 diagnostic experiment.

Protocol (see `lkhbench.injection` for why each step is required):

1. **Reference solution.** Shipped `.sol`, or a high-budget LKH run kept
   strictly outside the evaluated budget.
2. **Penalty file.** One uncontended run with `PI_FILE` to a new file, so LKH
   writes its ascent penalties.
3. **Arms.** For each arm, a second run supplies `PI_FILE` **and** a
   `CANDIDATE_FILE`.  Because `PI_FILE` exists, LKH skips the ascent and uses
   the file's candidate set verbatim.  Every arm — including the 0% control —
   uses `PI_FILE`, so the only difference between arms is the candidate
   content.

Arms: oracle 0/25/50/75/100% and random 0/25/50/75/100%.  The 0% oracle arm *is*
the control (LKH's own candidate set, ascent skipped); the random arm at the
same ratio is the size-matched control for edge quality.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from lkhbench.injection import (  # noqa: E402
    InjectionPlan,
    edges_of_cycle,
    edges_of_routes,
    inject,
    lkh_internal_dimension,
    read_candidate_file,
    write_candidate_file,
)
from lkhbench.lkh import decode_gain, parse_result_line, read_tsplib_tour  # noqa: E402
from lkhbench.runner import environment_snapshot, load_instance, manifest_entries  # noqa: E402

LKH = ROOT / "vendor" / "lkh3-official" / "LKH"
RATIOS = (0.0, 0.25, 0.5, 0.75, 1.0)


def _run(par_lines: list[str], workdir: Path) -> tuple[str, float]:
    import time
    workdir.mkdir(parents=True, exist_ok=True)
    (workdir / "run.par").write_text("\n".join(par_lines) + "\n")
    t0 = time.monotonic()
    proc = subprocess.run([str(LKH), "run.par"], cwd=workdir, capture_output=True, text=True,
                          timeout=7200)
    wall = time.monotonic() - t0
    (workdir / "log.txt").write_text(proc.stdout)
    return proc.stdout, wall


def reference_edges(inst, entry: dict, workdir: Path) -> tuple[set[tuple[int, int]], str]:
    inst_path = ROOT / entry["files"]["instance"]
    workdir.mkdir(parents=True, exist_ok=True)
    dst = workdir / inst_path.name
    if not dst.exists():
        dst.write_bytes(inst_path.read_bytes())
    depot = inst.depots[0] if inst.depots else 1
    sol = entry.get("files", {}).get("solution")
    if sol:
        routes = []
        for line in (ROOT / sol).read_text().splitlines():
            if line.lower().startswith("route"):
                routes.append([int(v) + 1 for v in line.split(":", 1)[1].split()])
        return edges_of_routes(routes, depot), f"shipped solution {sol}"
    _run([f"PROBLEM_FILE = {inst_path.name}", "TOUR_FILE = ref.tour",
          "RUNS = 3", "SEED = 1", "MAX_TRIALS = 1000"], workdir)
    tour = read_tsplib_tour(workdir / "ref.tour")[0]
    if not tour:
        raise SystemExit(f"no reference tour for {entry['id']}")
    return edges_of_cycle(tour), "LKH reference run (1000 trials x 3 runs)"


def ensure_penalties(inst_path: Path, workdir: Path) -> Path:
    """Write LKH's own penalties (Pi_FILE) and its own candidate set."""
    workdir.mkdir(parents=True, exist_ok=True)
    dst = workdir / inst_path.name
    if not dst.exists():
        dst.write_bytes(inst_path.read_bytes())
    pi = workdir / "pi.txt"
    cand = workdir / "base.cand"
    if not pi.exists():
        for stale in (cand,):
            if stale.exists():
                stale.unlink()
        _run([f"PROBLEM_FILE = {inst_path.name}", "RUNS = 1", "MAX_TRIALS = 1",
              f"PI_FILE = {pi.name}", f"CANDIDATE_FILE = {cand.name}"], workdir)
    if not cand.exists():
        raise SystemExit(f"could not capture base candidate set in {workdir}")
    return pi


def arm(inst_path: Path, workdir: Path, pi: Path, cand: Path, seed: int,
        max_trials: int, time_limit: float) -> dict:
    out, wall = _run([f"PROBLEM_FILE = {inst_path.name}", "RUNS = 1", f"SEED = {seed}",
                      f"MAX_TRIALS = {max_trials}", f"TIME_LIMIT = {time_limit:g}",
                      f"PI_FILE = {pi.name}", f"CANDIDATE_FILE = {cand.name}",
                      "TRACE_LEVEL = 1"], workdir)
    gain, _ = parse_result_line(out)
    cost, pen = decode_gain(gain) if gain is not None else (None, None)
    return {"gain": gain, "cost": cost, "penalty": pen, "wall_s": wall}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--instances", nargs="+", required=True)
    ap.add_argument("--max-trials", type=int, default=50)
    ap.add_argument("--time-limit", type=float, default=1800)
    ap.add_argument("--seeds", nargs="+", type=int, default=[1, 2, 3])
    ap.add_argument("--out", default="injection_v2")
    args = ap.parse_args()

    entries = manifest_entries()
    out_dir = ROOT / "data" / "runs" / args.out
    out_dir.mkdir(parents=True, exist_ok=True)
    rpath = out_dir / "results.json"
    results = json.loads(rpath.read_text()) if rpath.exists() else {}
    (out_dir / "environment.json").write_text(json.dumps(environment_snapshot(LKH), indent=2) + "\n")

    for iid in args.instances:
        entry = entries[iid]
        inst, _ = load_instance(iid)
        inst_path = ROOT / entry["files"]["instance"]
        base_dir = out_dir / "work" / iid
        ref, origin = reference_edges(inst, entry, base_dir)
        pi = ensure_penalties(inst_path, base_dir)
        cs = read_candidate_file(base_dir / "base.cand")
        nodes = sorted(cs.entries)
        non_ref = {(a, b) for a in nodes for b in nodes if a < b} - ref
        print(f"== {iid} n={inst.n} dim={cs.dimension} ref_edges={len(ref)} ({origin})", flush=True)

        for seed in args.seeds:
            for source, pool in (("oracle", ref), ("random", non_ref)):
                for ratio in RATIOS:
                    key = f"{iid}|{source}|{ratio}|s{seed}"
                    if key in results:
                        continue
                    plan = InjectionPlan(ratio=ratio, source=source, max_candidates=5, seed=seed)
                    cs_i = inject(cs, pool, plan)
                    # each arm is written as its own file and run in its own dir
                    arm_dir = base_dir / f"{source}_{ratio}_s{seed}"
                    arm_dir.mkdir(exist_ok=True)
                    (arm_dir / inst_path.name).write_bytes(inst_path.read_bytes())
                    (arm_dir / pi.name).write_bytes(pi.read_bytes())
                    write_candidate_file(arm_dir / "cand.cand", cs_i)
                    res = arm(inst_path, arm_dir, pi, arm_dir / "cand.cand", seed,
                              args.max_trials, args.time_limit)
                    res.update({"instance": iid, "arm": source, "ratio": ratio, "seed": seed,
                                "injected_slots": plan.slots() * len(nodes)})
                    results[key] = res
                    rpath.write_text(json.dumps(results, indent=2) + "\n")
                    print(f"   {source:6s} r={ratio:.2f} s{seed}: excess={res['penalty']} "
                          f"cost={res['cost']} wall={res['wall_s']:.1f}s", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
