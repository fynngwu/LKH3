"""Experiment A, analysis half -- where the preprocessing time of LKH-3 goes.

Phase 1 measured ascent (the subgradient optimisation used to compute alpha
values) at 79-95 % of TSP wall time above n ~ 1000.  Before any mechanism is
tried, this script answers:

A0a  phase attribution at equal trial budget: ascent, candidate generation,
     initial tour, search -- from the instrumented build, plus what
     `Ascent()` itself attributes to Minimum1TreeCost and NormalizeNodeList.
A0b  which *parameters* change preprocessing cost, and at what price in the
     final tour:  INITIAL_PERIOD, ASCENT_CANDIDATES, MAX_CANDIDATES,
     CANDIDATE_SET_TYPE = POPMUSIC.  Small budgets only: the question is the
     cost of preprocessing and whether the candidate set still supports the
     search, not final quality.
A0c  candidate-set quality of the cheaper constructions (coverage of the
     reference tour and average candidate distance) -- Phase 1's H1 result is
     that coverage is saturated, so a cheaper construction must not drop it.

A5's prerequisite is checked in the report, not here: the search reads
`CandidateSet` (and its Cost fields), `Pi`, `BackboneCandidateSet`,
`FirstActive`/`LastActive` and the segment tree.  Anything that rewrites
Pi/candidates mid-run must refresh all of them.

usage: python experiments/diag_ascent.py [--workers 3]
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "experiments"))

from lkhbench.lkh import read_tsplib_tour  # noqa: E402
from lkhbench.runner import load_instance  # noqa: E402

OUT = ROOT / "data" / "analysis" / "phase2_diag_ascent.json"
WORK = ROOT / "data" / "runs" / "phase2_diag_ascent"
REFERENCE = ROOT / "vendor" / "lkh3-official" / "LKH"
INSTRUMENTED = ROOT / "vendor" / "lkh3-instrumented" / "LKH"

# TSP sizes spanning the Phase 1 range, plus a small control
P0_LARGE = ["TSP-pr2392", "TSP-pcb3038", "TSP-fnl4461", "TSP-rl5915",
            "TSP-pla7397", "TSP-brd14051"]
P0_SMALL = ["TSP-eil101", "TSP-att532", "TSP-pr1002", "TSP-vm1084"]
DIAG_TRIALS = 5


def run(binary: Path, inst_path: Path, workdir: Path, params: dict, timeout=3600) -> str:
    workdir.mkdir(parents=True, exist_ok=True)
    (workdir / "lkh.par").write_text("".join(f"{k} = {v}\n" for k, v in params.items()))
    t0 = time.monotonic()
    proc = subprocess.run([str(binary), "lkh.par"], cwd=workdir, capture_output=True,
                          text=True, timeout=timeout)
    out = proc.stdout
    (workdir / "lkh.log").write_text(out)
    (workdir / "wall.txt").write_text(f"{time.monotonic() - t0:.3f}")
    return out


def numbers(log: str) -> dict:
    out = {}
    for pat, key, cast in (
        (r"Ascent time = ([0-9.]+)", "ascent_s", float),
        (r"Preprocessing time = ([0-9.]+)", "preprocessing_s", float),
        (r"Lower bound = ([-0-9.]+)", "lower_bound", float),
        (r"Cand\.avg = ([0-9.]+)", "cand_avg", float),
        (r"Cost\.min = (\d+)", "cost_min", int),
        (r"Time\.total = ([0-9.]+)", "total_s", float),
        (r"^\* (\d+): Cost = (\d+)", None, None),
    ):
        m = re.search(pat, log, re.M)
        if m and key:
            out[key] = cast(m.group(1))
    # Phase 1's profiled build reports Minimum1TreeCost / NormalizeNodeList
    for name in ("Minimum1TreeCost", "NormalizeNodeList", "Ascent", "CreateCandidateSet",
                 "GenerateCandidates", "LinKernighan"):
        m = re.search(rf"^\s+([0-9.]+)\s+[0-9.]+\s+[0-9.]+\s+\d+\s+[\d.]+\s+[\d.]+\s+{name}$", log, re.M)
        if m:
            out[f"gprof_{name}_s"] = float(m.group(1))
    for m in re.finditer(r"^# instr\.(\w+)\.(calls|sec) = ([-0-9.eE]+)$", log, re.M):
        out[f"instr_{m.group(1)}_{m.group(2)}"] = float(m.group(3))
    return out


def coverage(candidates: dict[int, list[int]], tour: list[int]) -> dict:
    edges = set()
    n = len(tour)
    for i in range(n):
        a, b = tour[i], tour[(i + 1) % n]
        edges.add((min(a, b), max(a, b)))
    have = {e for i, cs in candidates.items() for e in ((min(i, c), max(i, c)) for c in cs)}
    return {"tour_edges": len(edges), "covered": len(edges & have),
            "coverage": len(edges & have) / len(edges)}


def parse_candidates(path: Path) -> dict[int, list[int]]:
    cands: dict[int, list[int]] = {}
    if not path.exists():
        return cands
    for line in path.read_text().splitlines():
        if line.startswith("EOF"):
            break
        parts = line.split()
        if not parts or not parts[0].rstrip(":").isdigit():
            continue
        node = int(parts[0].rstrip(":"))
        cands[node] = [int(v) for v in parts[1:]]
    return cands


def job(iid: str, arm: dict, binary: Path, tag: str) -> dict:
    inst, entry = load_instance(iid)
    d = WORK / tag / iid
    params = {
        "PROBLEM_FILE": inst.source_path.name,
        "TOUR_FILE": "tour.tour",
        "RUNS": "1",
        "SEED": "1",
        "TIME_LIMIT": "3600",
        "TRACE_LEVEL": "1",
        "MAX_TRIALS": str(DIAG_TRIALS),
    }
    params.update(arm.get("params", {}))
    if arm.get("candidates"):
        params["CANDIDATE_FILE"] = "cands.txt"
    if arm.get("gprof"):
        binary = ROOT / "vendor" / "lkh3-profiled-gprof" / "LKH"
    if not (d / inst.source_path.name).exists():
        d.mkdir(parents=True, exist_ok=True)
        (d / inst.source_path.name).write_bytes(inst.source_path.read_bytes())
    log = run(binary, inst.source_path, d, params)
    rec = {"instance": iid, "arm": arm["name"], **numbers(log),
           "wall_s": float((d / "wall.txt").read_text()) if (d / "wall.txt").exists() else None}
    tour = read_tsplib_tour(d / "tour.tour")
    rec["tour_ok"] = bool(tour)
    if arm.get("candidates"):
        cands = parse_candidates(d / "cands.txt")
        if tour and cands:
            rec.update(coverage(cands, tour[0]))
        rec["mean_candidate_degree"] = (sum(len(v) for v in cands.values()) / len(cands)) if cands else 0
    rec["log"] = d / "lkh.log"
    return rec


ARMS = [
    {"name": "baseline", "params": {}},
    {"name": "baseline-gprof", "params": {}, "gprof": True},
    {"name": "period-10", "params": {"INITIAL_PERIOD": "10"}},
    {"name": "period-30", "params": {"INITIAL_PERIOD": "30"}},
    {"name": "period-80", "params": {"INITIAL_PERIOD": "80"}},
    {"name": "ascentcand-20", "params": {"ASCENT_CANDIDATES": "20"}},
    {"name": "ascentcand-100", "params": {"ASCENT_CANDIDATES": "100"}},
    {"name": "maxcand-10", "params": {"MAX_CANDIDATES": "10"}},
    {"name": "popmusic", "params": {"CANDIDATE_SET_TYPE": "POPMUSIC"}},
    {"name": "popmusic-s20", "params": {"CANDIDATE_SET_TYPE": "POPMUSIC", "POPMUSIC_SAMPLE_SIZE": "20"}},
]


def main() -> int:
    import argparse

    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--instances", nargs="*", default=None)
    ap.add_argument("--arms", nargs="*", default=None)
    args = ap.parse_args()
    ids = args.instances or P0_LARGE
    arms = [a for a in ARMS if not args.arms or a["name"] in args.arms]
    tiny = {"TSP-eil101", "TSP-att532", "TSP-pr1002"}
    jobs = []
    for iid in ids:
        for arm in arms:
            if arm["name"] not in ("baseline", "baseline-gprof") and iid in tiny:
                continue
            binary = INSTRUMENTED if arm["name"] == "baseline" else REFERENCE
            jobs.append((iid, arm, binary, arm["name"]))
    recs = []
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futs = [pool.submit(job, *j) for j in jobs]
        for f in futs:
            try:
                recs.append(f.result())
            except Exception as exc:
                recs.append({"error": repr(exc)})
    clean = [{k: v for k, v in r.items() if k != "log"} | {"log": str(r["log"]) if "log" in r else None}
             for r in recs]
    OUT.write_text(json.dumps(clean, indent=1) + "\n")
    for r in clean:
        if "error" in r:
            print("ERR", r["error"])
            continue
        print(f"{r['instance']:14s} {r['arm']:16s} pre={r.get('preprocessing_s', 0):7.2f}s "
              f"ascent={r.get('ascent_s', 0):7.2f}s total={r.get('total_s', 0):7.2f}s "
              f"cost={r.get('cost_min')} cand_avg={r.get('cand_avg')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
