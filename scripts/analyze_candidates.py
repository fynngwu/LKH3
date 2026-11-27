#!/usr/bin/env python3
"""Measure how much of a reference solution's edge set LKH-3's candidates cover.

This quantifies the premise behind the injection experiment: if LKH's default
candidate set already contains most of the optimal tour's edges, then injecting
oracle edges has little room to help, and the bottleneck must lie elsewhere.

For each instance we:
  1. obtain a reference tour (solve once with a generous budget, or use a
     shipped `.sol` where one exists);
  2. dump LKH's default candidate set by giving `CANDIDATE_FILE` a *new* file
     name — LKH writes its candidates to that file when none were read;
  3. report coverage: share of reference edges present, share of candidate
     edges that are reference edges, and the per-node view.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from lkhbench.injection import edges_of_cycle, edges_of_routes  # noqa: E402
from lkhbench.lkh import read_sintef_solution, read_tsplib_tour  # noqa: E402
from lkhbench.runner import load_instance, manifest_entries  # noqa: E402

LKH = ROOT / "vendor" / "lkh3-official" / "LKH"
OUT = ROOT / "data" / "analysis" / "candidate_coverage.json"


def read_candidate_file(path: Path) -> tuple[int, dict[int, list[int]]]:
    """Parse LKH's candidate file; ignores the trailing `EOF` marker."""
    toks = [t for t in path.read_text().split() if t.lstrip("-").isdigit()]
    n, i, out = int(toks[0]), 1, {}
    while i + 2 < len(toks):
        node, _dad, cnt = int(toks[i]), int(toks[i + 1]), int(toks[i + 2])
        i += 3
        nb = []
        for _ in range(cnt):
            nb.append(int(toks[i]))
            i += 2
        out[node] = nb
    return n, out


def reference_tour(inst, entry: dict, workdir: Path) -> tuple[list[int], str]:
    """A high-quality tour for the instance, plus where it came from."""
    workdir.mkdir(parents=True, exist_ok=True)
    sol = entry.get("files", {}).get("solution")
    inst_path = ROOT / entry["files"]["instance"]
    dst = workdir / inst_path.name
    if not dst.exists():
        dst.write_bytes(inst_path.read_bytes())
    if sol:
        p = ROOT / sol
        if inst.problem_type == "TSP":
            raise ValueError("TSP has no shipped .sol")
        routes = read_sintef_solution(p) if p.suffix == ".solution" else _sol_routes(p)
        return [n for r in routes for n in r], str(p)
    (workdir / "ref.par").write_text(
        f"PROBLEM_FILE = {inst_path.name}\nTOUR_FILE = {workdir / 'ref.tour'}\n"
        f"RUNS = 3\nSEED = 1\nMAX_TRIALS = 200\n"
    )
    subprocess.run([str(LKH), "ref.par"], cwd=workdir, capture_output=True, timeout=1800)
    return read_tsplib_tour(workdir / "ref.tour")[0], "LKH reference run (200 trials x 3 runs)"


def _sol_routes(p: Path) -> list[list[int]]:
    out = []
    for line in p.read_text().splitlines():
        if line.lower().startswith("route"):
            out.append([int(v) for v in line.split(":", 1)[1].split()])
    return out


def dump_candidates(inst, inst_path: Path, workdir: Path, max_candidates: int) -> tuple[int, dict]:
    workdir.mkdir(parents=True, exist_ok=True)
    dst = workdir / inst_path.name
    if not dst.exists():
        dst.write_bytes(inst_path.read_bytes())
    cand = workdir / "cand.dump"
    if cand.exists():
        cand.unlink()
    (workdir / "c.par").write_text(
        f"PROBLEM_FILE = {inst_path.name}\nRUNS = 1\nMAX_TRIALS = 1\n"
        f"MAX_CANDIDATES = {max_candidates}\nCANDIDATE_FILE = {cand.name}\n"
    )
    subprocess.run([str(LKH), "c.par"], cwd=workdir, capture_output=True, timeout=3600)
    if not cand.exists():
        raise SystemExit(f"candidate dump failed in {workdir}")
    return read_candidate_file(cand)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*", default=None)
    ap.add_argument("--max-candidates", type=int, default=5)
    args = ap.parse_args()

    entries = manifest_entries()
    ids = args.only or [i for i, e in entries.items() if e["split"] in ("dev", "val")]
    results = json.loads(OUT.read_text()) if OUT.exists() else {}

    for iid in ids:
        inst, entry = load_instance(iid)
        base = ROOT / "data" / "analysis" / "coverage" / iid
        tour, origin = reference_tour(inst, entry, base)
        depot = inst.depots[0] if inst.depots else 1
        ref_edges = (edges_of_cycle(tour) if inst.problem_type == "TSP"
                     else edges_of_routes([tour], depot))
        n, cand = dump_candidates(inst, ROOT / entry["files"]["instance"], base, args.max_candidates)
        have = {(min(a, b), max(a, b)) for a, nb in cand.items() for b in nb}
        # multi-route reference is a node sequence in route order; rebuild per route
        if inst.problem_type != "TSP":
            routes = _route_split(tour, depot)
            ref_edges = edges_of_routes(routes, depot)
        covered = ref_edges & have
        node_cover = [len([b for b in nb if (min(a, b), max(a, b)) in ref_edges]) / max(1, len(nb))
                      for a, nb in cand.items() if len(nb) > 2]
        rec = {
            "family": inst.family if hasattr(inst, "family") else entry["family"],
            "n": inst.n,
            "reference_origin": origin,
            "reference_edges": len(ref_edges),
            "candidates_per_node": sum(len(v) for v in cand.values()) / n,
            "edge_coverage_pct": 100.0 * len(covered) / max(1, len(ref_edges)),
            "candidate_purity_pct": 100.0 * sum(1 for a, nb in cand.items() for b in nb
                                                if (min(a, b), max(a, b)) in ref_edges)
                                    / max(1, sum(len(v) for v in cand.values())),
            "mean_node_coverage_pct": 100.0 * (sum(node_cover) / len(node_cover)) if node_cover else None,
        }
        results[iid] = rec
        print(f"{iid:20s} n={rec['n']:6d} ref_edges={rec['reference_edges']:6d} "
              f"coverage={rec['edge_coverage_pct']:5.1f}% purity={rec['candidate_purity_pct']:5.1f}% "
              f"node_cov={rec['mean_node_coverage_pct']:.1f}%")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(results, indent=2) + "\n")
    return 0


def _route_split(seq: list[int], depot: int) -> list[list[int]]:
    """Split a depot-separated concatenated route list into routes."""
    routes, cur = [], []
    for x in seq:
        if x == depot:
            if cur:
                routes.append(cur)
            cur = []
        else:
            cur.append(x)
    if cur:
        routes.append(cur)
    return routes


if __name__ == "__main__":
    raise SystemExit(main())
