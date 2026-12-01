"""R3 (struct-stats): acquisition driver.

Generates (a) verified LKH-3 tours at fixed wall budgets for several seeds on the
dev split, and (b) candidate-set / Delaunay dumps using an instrumented copy of
LKH-3 in /tmp/lkhdump (never the vendored tree).

Usage:
    python acquire.py plan                 # write /tmp/r3/plan/<shard>.txt
    python acquire.py worker <shard>       # execute one shard (pin externally)
    python acquire.py verify               # re-verify every tour, print table

Budget policy (wall clock, one process per job; pinned to cores 12-14):
    n <= 1100 : 20 s   (LKH usually stops when MAX_TRIALS = n is reached)
    n  ~2400..4500 : 60 s
    u5k,c5k : 90 s (LKH spends ~22 s in preprocessing at n=5k)
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tspio as T  # noqa: E402

WORK = Path("/tmp/r3")
TOURS = WORK / "tours"
DUMP = WORK / "dump"
RUNS = WORK / "runs"
PLAN = WORK / "plan"
OFFICIAL_LKH = T.ROOT / "vendor" / "lkh3-official" / "LKH"
PATCHED_LKH = Path("/tmp/lkhdump/LKH")

BUDGET = {"eil101": 10, "u1k": 20, "c1k": 20, "g1k": 20, "pr1002": 20,
          "u5k": 90, "c5k": 90, "pr2392": 60, "pcb3038": 60, "fnl4461": 60}
NSEEDS = {"eil101": 10, "u1k": 10, "c1k": 10, "g1k": 10, "pr1002": 10,
          "u5k": 8, "c5k": 8, "pr2392": 8, "pcb3038": 8, "fnl4461": 8}
VARIANTS = ("dt", "alpha5", "alpha10", "quad5", "quad10", "nn5")


def plan_jobs() -> list[dict]:
    jobs = []
    for inst in T.DEV:
        for seed in range(1, NSEEDS[inst] + 1):
            jobs.append({"kind": "tour", "inst": inst, "seed": seed,
                         "budget": BUDGET[inst]})
    for inst in T.DEV:
        for var in VARIANTS:
            jobs.append({"kind": "dump", "inst": inst, "var": var})
    return jobs


def job_dir(job: dict) -> Path:
    if job["kind"] == "tour":
        return RUNS / job["inst"] / f"seed{job['seed']}"
    return RUNS / job["inst"] / f"dump_{job['var']}"


def job_name(job: dict) -> str:
    if job["kind"] == "tour":
        return f"{job['inst']}:seed{job['seed']}"
    return f"{job['inst']}:dump:{job['var']}"


def run_job(job: dict) -> dict:
    d = job_dir(job)
    d.mkdir(parents=True, exist_ok=True)
    inst_path = T.DEV[job["inst"]]
    par: dict[str, str] = {"PROBLEM_FILE": str(inst_path)}
    env = dict(os.environ)
    env.pop("LKH_DUMP_DT", None)
    env.pop("LKH_DUMP_CAND", None)
    if job["kind"] == "tour":
        tourp = (TOURS / job["inst"] / f"seed{job['seed']}.tour")
        tourp.parent.mkdir(parents=True, exist_ok=True)
        par.update({"OUTPUT_TOUR_FILE": str(tourp), "RUNS": "1",
                    "SEED": str(job["seed"]),
                    "TIME_LIMIT": str(job["budget"]), "TRACE_LEVEL": "0"})
        binary = OFFICIAL_LKH
    else:
        var = job["var"]
        if var == "dt":
            env["LKH_DUMP_DT"] = str(DUMP / f"{job['inst']}.dt")
            par.update({"CANDIDATE_SET_TYPE": "QUADRANT", "MAX_CANDIDATES": "5"})
        elif var.startswith("alpha"):
            k = var[len("alpha"):]
            env["LKH_DUMP_CAND"] = str(DUMP / f"{job['inst']}.{var}")
            par.update({"MAX_CANDIDATES": k})
        elif var.startswith("quad"):
            k = var[len("quad"):]
            env["LKH_DUMP_CAND"] = str(DUMP / f"{job['inst']}.{var}")
            par.update({"CANDIDATE_SET_TYPE": "QUADRANT", "MAX_CANDIDATES": k})
        elif var.startswith("nn"):
            k = var[len("nn"):]
            env["LKH_DUMP_CAND"] = str(DUMP / f"{job['inst']}.{var}")
            par.update({"CANDIDATE_SET_TYPE": "NEAREST-NEIGHBOR",
                        "MAX_CANDIDATES": k})
        par.update({"RUNS": "1", "SEED": "1", "TIME_LIMIT": "1",
                    "TRACE_LEVEL": "0"})
        binary = PATCHED_LKH
    parp = d / "run.par"
    parp.write_text("\n".join(f"{k} = {v}" for k, v in par.items()) + "\n")
    t0 = time.time()
    with open(d / "solver.log", "w") as lg:
        rc = subprocess.call([str(binary), str(parp)], stdout=lg, stderr=subprocess.STDOUT,
                             cwd=str(d), env=env)
    wall = time.time() - t0
    meta = {"job": job, "rc": rc, "wall_s": round(wall, 2),
            "params": par, "binary": str(binary)}
    (d / "meta.json").write_text(json.dumps(meta, indent=1))
    return meta


def cmd_worker(shard: int, nshards: int) -> None:
    jobs = plan_jobs()
    mine = [j for i, j in enumerate(jobs) if i % nshards == shard]
    print(f"shard {shard}: {len(mine)} jobs", flush=True)
    for k, job in enumerate(mine):
        nm = job_name(job)
        try:
            meta = run_job(job)
            print(f"[{shard}] {k+1}/{len(mine)} {nm} rc={meta['rc']} {meta['wall_s']}s",
                  flush=True)
        except Exception as e:  # keep going; report at end
            print(f"[{shard}] {k+1}/{len(mine)} {nm} FAILED {e}", flush=True)


def cmd_plan(nshards: int = 3) -> None:
    jobs = plan_jobs()
    PLAN.mkdir(parents=True, exist_ok=True)
    tot = 0
    for s in range(nshards):
        mine = [j for i, j in enumerate(jobs) if i % nshards == s]
        (PLAN / f"{s}.txt").write_text("\n".join(json.dumps(j) for j in mine) + "\n")
        est = sum(j.get("budget", 2) for j in mine)
        tot += est
        print(f"shard {s}: {len(mine)} jobs, worst-case {est}s")
    print(f"total worst-case {tot}s")


def cmd_verify() -> None:
    rows = []
    for inst_name in T.DEV:
        inst = T.parse_instance(inst_name)
        best, best_seed = None, None
        for seed in range(1, NSEEDS[inst_name] + 1):
            p = TOURS / inst_name / f"seed{seed}.tour"
            if not p.exists():
                rows.append({"inst": inst_name, "n": inst.n, "seed": seed,
                             "tour": str(p), "cost": None, "ok": False})
                continue
            tour = T.read_lkh_tour(p, inst.n)
            cost = inst.tour_length(tour)
            ok = True
            if inst.optimum:
                assert cost >= inst.optimum
            if best is None or cost < best:
                best, best_seed = cost, seed
            rows.append({"inst": inst_name, "n": inst.n, "seed": seed,
                         "tour": str(p), "cost": cost, "ok": ok})
        rows.append({"inst": inst_name, "n": inst.n, "seed": "BEST",
                     "tour": "", "cost": best, "ok": True,
                     "best_seed": best_seed,
                     "optimum": inst.optimum,
                     "gap_pct": (None if not inst.optimum else
                                 100.0 * (best - inst.optimum) / inst.optimum)})
    (WORK / "tour_verify.json").write_text(json.dumps(rows, indent=1))
    for r in rows:
        if r["seed"] == "BEST":
            print(f"{r['inst']:9s} n={r['n']:5d} best={r['cost']} "
                  f"opt={r['optimum']} gap={r.get('gap_pct')}")


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "plan":
        cmd_plan()
    elif cmd == "worker":
        cmd_worker(int(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 3)
    elif cmd == "verify":
        cmd_verify()
    else:
        raise SystemExit(f"unknown command {cmd}")
