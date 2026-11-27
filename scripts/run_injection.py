#!/usr/bin/env python3
"""Diagnostic experiment: does candidate-edge coverage limit LKH-3?

Hypothesis H1 (pre-registered): LKH-3's search is limited by candidate
coverage, i.e. giving it edges of a near-optimal tour that α-nearness missed
will improve the achieved cost at equal budget.

Design
------
* **Injection ratios** {0, 25, 50, 75, 100}% of each node's `MAX_CANDIDATES`
  slots, taken from the reference (best-known) solution.
* **Random control**: the same ratio and the same slot count, but edges drawn
  uniformly from non-reference pairs.  Without this, any gain could be caused
  simply by giving the search *more* edges.
* **Constant everything else**: same seed, same `MAX_TRIALS`/`TIME_LIMIT`, same
  binary; only the candidate file differs.
* **Oracle isolation**: the reference solution is read from the shipped `.sol`
  or from a separate high-budget run; it never enters the evaluated run's
  budget.  Results from the oracle arm are reported as an upper bound on what
  candidate improvement could buy, never as an algorithm result.

Sequencing: TSP first (small, no feasibility complications), then CVRP if the
TSP mechanism shows a measurable effect.
"""
from __future__ import annotations

import argparse
import json
import statistics
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from lkhbench.injection import (  # noqa: E402
    InjectionPlan,
    build_injection,
    edges_of_cycle,
    edges_of_routes,
    write_candidate_file,
)
from lkhbench.lkh import decode_gain, parse_result_line, read_sintef_solution, read_tsplib_tour  # noqa: E402
from lkhbench.runner import environment_snapshot, load_instance, manifest_entries  # noqa: E402

LKH = ROOT / "vendor" / "lkh3-official" / "LKH"
RATIOS = (0.0, 0.25, 0.5, 0.75, 1.0)
ARMS = ("oracle", "random")


def reference_solution(inst, entry: dict, workdir: Path) -> tuple[set[tuple[int, int]], str]:
    """Edges of a near-optimal reference solution plus its provenance."""
    inst_path = ROOT / entry["files"]["instance"]
    workdir.mkdir(parents=True, exist_ok=True)
    dst = workdir / inst_path.name
    if not dst.exists():
        dst.write_bytes(inst_path.read_bytes())
    depot = inst.depots[0] if inst.depots else 1
    sol = entry.get("files", {}).get("solution")
    if sol:
        routes = _sol_routes(ROOT / sol)
        return edges_of_routes(routes, depot), f"shipped solution {sol}"
    (workdir / "ref.par").write_text(
        f"PROBLEM_FILE = {inst_path.name}\nTOUR_FILE = ref.tour\n"
        f"RUNS = 3\nSEED = 1\nMAX_TRIALS = 500\n"
    )
    subprocess.run([str(LKH), "ref.par"], cwd=workdir, capture_output=True, timeout=7200)
    tour = read_tsplib_tour(workdir / "ref.tour")[0]
    if not tour:
        raise SystemExit(f"could not produce a reference tour for {entry['id']}")
    return edges_of_cycle(tour), "LKH high-budget reference run (500 trials x 3 runs)"


def _sol_routes(p: Path) -> list[list[int]]:
    """Shipped .sol routes, converted from 0-based customer ids to node ids."""
    out = []
    for line in p.read_text().splitlines():
        if line.lower().startswith("route"):
            out.append([int(v) + 1 for v in line.split(":", 1)[1].split()])
    return out


def run_arm(inst, inst_path: Path, workdir: Path, cand_file: Path | None, max_trials: int,
            seed: int, time_limit: float) -> dict:
    workdir.mkdir(parents=True, exist_ok=True)
    dst = workdir / inst_path.name
    if not dst.exists():
        dst.write_bytes(inst_path.read_bytes())
    if cand_file is not None and not (workdir / cand_file.name).exists():
        (workdir / cand_file.name).write_bytes(cand_file.read_bytes())
    lines = [f"PROBLEM_FILE = {inst_path.name}", f"RUNS = 1", f"SEED = {seed}",
             f"MAX_TRIALS = {max_trials}", f"TIME_LIMIT = {time_limit:g}", "TRACE_LEVEL = 1"]
    if cand_file is not None:
        lines.append(f"CANDIDATE_FILE = {cand_file.name}")
    (workdir / "run.par").write_text("\n".join(lines) + "\n")
    proc = subprocess.run([str(LKH), "run.par"], cwd=workdir, capture_output=True,
                          text=True, timeout=time_limit + 3600)
    gain, _ = parse_result_line(proc.stdout)
    cost, pen = decode_gain(gain) if gain is not None else (None, None)
    (workdir / "log.txt").write_text(proc.stdout)
    return {"gain": gain, "cost": cost, "penalty": pen}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--instances", nargs="+", required=True)
    ap.add_argument("--max-trials", type=int, default=50)
    ap.add_argument("--time-limit", type=float, default=600)
    ap.add_argument("--seeds", nargs="+", type=int, default=[1, 2, 3])
    ap.add_argument("--out", default="injection")
    args = ap.parse_args()

    entries = manifest_entries()
    out_dir = ROOT / "data" / "runs" / args.out
    out_dir.mkdir(parents=True, exist_ok=True)
    results_path = out_dir / "results.json"
    results = json.loads(results_path.read_text()) if results_path.exists() else {}
    (out_dir / "environment.json").write_text(json.dumps(environment_snapshot(LKH), indent=2) + "\n")

    for iid in args.instances:
        entry = entries[iid]
        inst, _ = load_instance(iid)
        inst_path = ROOT / entry["files"]["instance"]
        base = out_dir / "work" / iid
        ref_edges, origin = reference_solution(inst, entry, base)
        nodes = sorted(inst.coords)
        all_pairs = {(a, b) for a in nodes for b in nodes if a < b} - ref_edges
        print(f"== {iid} n={inst.n} reference edges={len(ref_edges)} ({origin})", flush=True)

        for seed in args.seeds:
            # baseline: no candidate file at all
            key0 = f"{iid}|none|0.0|s{seed}"
            if key0 not in results:
                r = run_arm(inst, inst_path, out_dir / "work" / iid / f"none_s{seed}", None,
                            args.max_trials, seed, args.time_limit)
                results[key0] = {**r, "arm": "none", "ratio": 0.0, "seed": seed, "instance": iid}
                results_path.write_text(json.dumps(results, indent=2) + "\n")
            for arm in ARMS:
                pool = ref_edges if arm == "oracle" else all_pairs
                for ratio in RATIOS:
                    if ratio == 0.0:
                        continue  # covered by the `none` baseline
                    key = f"{iid}|{arm}|{ratio}|s{seed}"
                    if key in results:
                        continue
                    plan = InjectionPlan(ratio=ratio, source=arm, max_candidates=5, seed=seed)
                    inj = build_injection(inst, nodes, pool, plan)
                    cand = write_candidate_file(
                        out_dir / "work" / iid / f"cand_{arm}_{ratio}_s{seed}.cand", nodes, inj)
                    r = run_arm(inst, inst_path,
                                out_dir / "work" / iid / f"{arm}_{ratio}_s{seed}", cand,
                                args.max_trials, seed, args.time_limit)
                    results[key] = {**r, "arm": arm, "ratio": ratio, "seed": seed, "instance": iid,
                                    "injected_edges": sum(len(v) for v in inj.values())}
                    results_path.write_text(json.dumps(results, indent=2) + "\n")
                    print(f"   {arm:6s} r={ratio:.2f} s{seed}: penalty={r['penalty']} cost={r['cost']}",
                          flush=True)

    print_summary(results, args.instances)
    return 0


def print_summary(results: dict, instances: list[str]) -> None:
    print(f"\n{'instance':20s} {'arm':7s} {'ratio':>5s} {'penalty':>8s} {'cost':>12s} {'n':>3s}")
    for iid in instances:
        rows = {k: v for k, v in results.items() if v["instance"] == iid}
        groups: dict[tuple[str, float], list[dict]] = {}
        for v in rows.values():
            groups.setdefault((v["arm"], v["ratio"]), []).append(v)
        for (arm, ratio), vs in sorted(groups.items()):
            pens = [v["penalty"] for v in vs if v["penalty"] is not None]
            feas = [v["cost"] for v in vs if v["penalty"] == 0 and v["cost"] is not None]
            print(f"{iid:20s} {arm:7s} {ratio:5.2f} {statistics.mean(pens) if pens else -1:8.1f} "
                  f"{(statistics.mean(feas) if feas else float('nan')):12.1f} {len(vs):3d}")


if __name__ == "__main__":
    raise SystemExit(main())
