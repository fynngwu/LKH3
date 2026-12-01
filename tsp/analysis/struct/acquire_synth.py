"""R3 (struct-stats): synthetic law-fitting instances + extra LKH-3 runs.

These instances are generated for R3 analysis only (uniform / exact grid /
jittered grid / clustered) and live in /tmp; they are NOT part of the programme
benchmark splits.  Purpose:

  * backbone disagreement vs n: fixed protocol is "default MAX_TRIALS = n"
    (LKH-3's own default when MAX_TRIALS is unset) with TIME_LIMIT=180 s as a
    safety cap, so the number of independent LK trials is exactly n;
  * exact-grid degeneracy: d x d grids with NO jitter (the programme's g1k is
    jittered by +-20% of the spacing, so it does not test exact ties), with
    known optimum d^2 * spacing for even d (unit-edge Hamiltonian cycle);
  * candidate-set comparison: default alpha-5 vs quadrant-5 vs NN-5 vs
    Delaunay candidates at equal protocol on exact grids.

Usage: .venv/bin/python acquire_synth.py plan|worker <shard> <nshards>|verify
"""
from __future__ import annotations

import json
import math
import os
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import acquire as A  # noqa: E402
import tspio as T  # noqa: E402

SYNTH = T.WORK / "synth"
SYNTH_TOURS = T.WORK / "synth_tours"
SIDE = 100000.0
SPACING = 1000
CONFIGS = {"default": {},
           "quad5": {"CANDIDATE_SET_TYPE": "QUADRANT", "MAX_CANDIDATES": "5"},
           "nn5": {"CANDIDATE_SET_TYPE": "NEAREST-NEIGHBOR", "MAX_CANDIDATES": "5"},
           "delaunay": {"CANDIDATE_SET_TYPE": "DELAUNAY", "MAX_CANDIDATES": "5"}}


def _write(path: Path, name: str, xy: np.ndarray) -> None:
    lines = [f"NAME : {name}", "TYPE : TSP", f"DIMENSION : {len(xy)}",
             "EDGE_WEIGHT_TYPE : EUC_2D", "NODE_COORD_SECTION"]
    for i, (x, y) in enumerate(np.asarray(xy, dtype=np.int64), 1):
        lines.append(f"{i} {x} {y}")
    lines.append("EOF")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n")


def uniform_coords(n: int, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    return rng.uniform(0, SIDE, size=(n, 2))


def clustered_coords(n: int, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    k = max(3, n // 50)
    centers = rng.uniform(0.05 * SIDE, 0.95 * SIDE, size=(k, 2))
    sigma = 0.012 * SIDE * max(1.0, (300.0 / k) ** 0.25)
    lab = rng.integers(0, k, size=n)
    return centers[lab] + rng.normal(0, sigma, size=(n, 2))


def grid_coords(d: int, jitter: bool, seed: int = 0) -> np.ndarray:
    sp = SIDE / d
    gx, gy = np.meshgrid(np.arange(d) * sp, np.arange(d) * sp)
    pts = np.stack([gx.ravel(), gy.ravel()], axis=1)
    if jitter:
        rng = np.random.default_rng(seed)
        pts = pts + rng.uniform(-0.2 * sp, 0.2 * sp, size=pts.shape)
    return pts


def spec() -> dict:
    """name -> (coords, optimum or None)."""
    out = {}
    for n, sd in ((1500, 107), (2000, 108), (3000, 109), (4000, 110)):
        out[f"su{n}"] = (uniform_coords(n, sd), None)
    for n, sd in ((2000, 111), (4000, 112)):
        out[f"sc{n}"] = (clustered_coords(n, sd), None)
    for d in (20, 32, 50):
        xy = grid_coords(d, jitter=False)
        # optimum = number of edges * spacing (unit-edge Hamiltonian cycle,
        # exists for even d); int rounding of spacing is exact for d | 100000
        sp = SIDE / d
        opt = int(round(d * d * sp)) if d % 2 == 0 else None
        out[f"xg{d*d}"] = (xy, opt)
    out["jg1024"] = (grid_coords(32, jitter=True, seed=15), None)
    return out


def jobs() -> list[dict]:
    js = []
    sp = spec()
    for name, (xy, opt) in sp.items():
        path = SYNTH / f"{name}.tsp"
        if not path.exists():
            _write(path, name, np.rint(xy).astype(np.int64))
        for seed in range(1, 7):
            js.append({"kind": "tour", "inst": name, "seed": seed,
                       "path": str(path), "budget": 180})
    # candidate-set configuration comparison on exact grids
    for name in ("xg1024", "xg2500"):
        for cfg in ("quad5", "nn5", "delaunay"):
            for seed in range(1, 5):
                js.append({"kind": "tour", "inst": f"{name}__{cfg}",
                           "seed": seed, "path": str(SYNTH / f"{name}.tsp"),
                           "budget": 180, "params": CONFIGS[cfg]})
    # graph/candidate dumps for synthetic instances
    for name in sp:
        for var in ("dt", "alpha5", "quad5", "quad10", "nn5"):
            js.append({"kind": "dump", "inst": name, "var": var,
                       "path": str(SYNTH / f"{name}.tsp")})
    return js


def run_job(job: dict) -> dict:
    name, seed = job["inst"], job["seed"]
    d = T.WORK / "synth_runs" / name / f"seed{seed}"
    d.mkdir(parents=True, exist_ok=True)
    tourp = SYNTH_TOURS / name / f"seed{seed}.tour"
    tourp.parent.mkdir(parents=True, exist_ok=True)
    par = {"PROBLEM_FILE": job["path"], "OUTPUT_TOUR_FILE": str(tourp),
           "RUNS": "1", "SEED": str(seed), "TIME_LIMIT": str(job["budget"]),
           "TRACE_LEVEL": "0"}
    par.update(job.get("params", {}))
    (d / "run.par").write_text("\n".join(f"{k} = {v}" for k, v in par.items()) + "\n")
    t0 = time.time()
    with open(d / "solver.log", "w") as lg:
        rc = subprocess.call([str(A.OFFICIAL_LKH), str(d / "run.par")], stdout=lg,
                             stderr=subprocess.STDOUT, cwd=str(d))
    wall = time.time() - t0
    meta = {"job": job, "rc": rc, "wall_s": round(wall, 2), "params": par}
    (d / "meta.json").write_text(json.dumps(meta, indent=1))
    return meta


def run_dump(job: dict) -> dict:
    name, var = job["inst"], job["var"]
    name0 = name.split("__")[0]
    d = T.WORK / "synth_runs" / f"dump_{name0}_{var}"
    d.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ)
    env.pop("LKH_DUMP_DT", None)
    env.pop("LKH_DUMP_CAND", None)
    par = {"PROBLEM_FILE": job["path"], "RUNS": "1", "SEED": "1",
           "TIME_LIMIT": "1", "TRACE_LEVEL": "0"}
    if var == "dt":
        env["LKH_DUMP_DT"] = str(T.DUMP / f"{name0}.dt")
        par.update({"CANDIDATE_SET_TYPE": "QUADRANT", "MAX_CANDIDATES": "5"})
    elif var.startswith("alpha"):
        env["LKH_DUMP_CAND"] = str(T.DUMP / f"{name0}.{var}")
        par.update({"MAX_CANDIDATES": var[len("alpha"):]})
    elif var.startswith("quad"):
        env["LKH_DUMP_CAND"] = str(T.DUMP / f"{name0}.{var}")
        par.update({"CANDIDATE_SET_TYPE": "QUADRANT",
                    "MAX_CANDIDATES": var[len("quad"):]})
    elif var.startswith("nn"):
        env["LKH_DUMP_CAND"] = str(T.DUMP / f"{name0}.{var}")
        par.update({"CANDIDATE_SET_TYPE": "NEAREST-NEIGHBOR",
                    "MAX_CANDIDATES": var[len("nn"):]})
    (d / "run.par").write_text("\n".join(f"{k} = {v}" for k, v in par.items()) + "\n")
    t0 = time.time()
    with open(d / "solver.log", "w") as lg:
        rc = subprocess.call([str(A.PATCHED_LKH), str(d / "run.par")],
                             stdout=lg, stderr=subprocess.STDOUT,
                             cwd=str(d), env=env)
    wall = time.time() - t0
    meta = {"job": job, "rc": rc, "wall_s": round(wall, 2), "params": par}
    (d / "meta.json").write_text(json.dumps(meta, indent=1))
    return meta


def cmd_worker(shard: int, nshards: int = 3) -> None:
    js = jobs()
    mine = [j for i, j in enumerate(js) if i % nshards == shard]
    print(f"synth shard {shard}: {len(mine)} jobs", flush=True)
    for k, job in enumerate(mine):
        nm = f"{job['inst']}:{job['kind']}:{job.get('var', job.get('seed'))}"
        try:
            meta = (run_dump(job) if job["kind"] == "dump" else run_job(job))
            print(f"[s{shard}] {k+1}/{len(mine)} {nm} rc={meta['rc']} "
                  f"{meta['wall_s']}s", flush=True)
        except Exception as e:
            print(f"[s{shard}] {k+1}/{len(mine)} {nm} FAILED {e}", flush=True)


def cmd_plan() -> None:
    js = jobs()
    print(f"{len(js)} synth jobs")
    for s in range(3):
        mine = [j for i, j in enumerate(js) if i % 3 == s]
        print(f" shard {s}: {len(mine)} jobs, worst {sum(j.get('budget',2) for j in mine)}s")


def cmd_verify() -> None:
    out = {}
    for name, (xy, opt) in spec().items():
        costs = []
        for seed in range(1, 7):
            p = SYNTH_TOURS / name / f"seed{seed}.tour"
            if not p.exists():
                continue
            inst = T.parse_instance(name, SYNTH / f"{name}.tsp")
            tour = T.read_lkh_tour(p, inst.n)
            costs.append(inst.tour_length(tour))
        out[name] = {"n": len(xy), "opt": opt,
                     "costs": costs,
                     "best": min(costs) if costs else None,
                     "gap_pct": (None if not opt or not costs else
                                 100.0 * (min(costs) - opt) / opt)}
    (T.WORK / "synth_verify.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "plan":
        cmd_plan()
    elif cmd == "worker":
        cmd_worker(int(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 3)
    elif cmd == "verify":
        cmd_verify()
    else:
        raise SystemExit(cmd)
