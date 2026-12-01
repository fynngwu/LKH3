#!/usr/bin/env python3
"""M-F data generation: LKH-3 per-trial traces (TRACE_LEVEL=2) + final tours.

Instrument: vendor/lkh3-official/LKH, one process per core, at most 2 concurrent
(taskset -c 13 / -c 14). Config per run: DELAUNAY candidate set + INITIAL_PERIOD
100 (cheap preprocessing, see R1 notes) so nearly the whole budget is trials;
this is the *search instrument*, documented per cell in meta.csv.

Output (all under tsp/routes/mf_info/data/):
  traces.csv        run_id,tag,instance,n,budget,seed,trial,cost,impr,time_s
                    (time_s is LKH's FindTour-relative trial-end time; trial is
                     the discrete trial index - the primary time variable here)
  runs.csv          per-run metadata: wall, preproc, #trials, #improvements,
                    best cost, verified final tour cost
  tours/<instance>/<tag>_seed<S>.tsp   final best tour of each run (for
                    replica-overlap / ensemble analysis)
  logs/<tag>/<instance>/seed<S>/       raw solver.log + run.par

Usage: .venv/bin/python tsp/routes/mf_info/src/gen_traces.py plan.json
"""
from __future__ import annotations

import csv
import json
import os
import re
import signal
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
LKH = ROOT / "vendor" / "lkh3-official" / "LKH"
MF = ROOT / "tsp" / "routes" / "mf_info"
DATA = MF / "data"
sys.path.insert(0, str(ROOT / "tsp"))
import harness  # noqa: E402

RE_IMPROVE = re.compile(r"^\*\s+(\d+):\s+Cost = (\d+).*?Time = ([0-9.]+) sec")
RE_FLAT = re.compile(r"^\s{2,}(\d+):\s+Cost = (\d+).*?Time = ([0-9.]+) sec")
RE_PREP = re.compile(r"Preprocessing time = ([0-9.]+) sec")
RE_RUNLINE = re.compile(r"^Run (\d+):\s+Cost = (\d+).*?Time = ([0-9.]+) sec")


def inst_path(name: str) -> Path:
    p = Path(name)
    if p.exists():
        return p.resolve()
    for s in harness.suite_instances():
        if s["name"] == name:
            return Path(s["path"]).resolve()
    raise SystemExit(f"unknown instance {name}")


def spawn(cell: dict, core: int):
    tag = cell["tag"]
    inst = inst_path(cell["instance"])
    name = inst.stem
    seed = int(cell["seed"])
    budget = float(cell["budget"])
    d = DATA / "logs" / tag / name / f"seed{seed}"
    d.mkdir(parents=True, exist_ok=True)
    out_tour = (d / "best.tour").resolve()
    params = {"PROBLEM_FILE": str(inst), "OUTPUT_TOUR_FILE": str(out_tour),
              "RUNS": "1", "SEED": str(seed), "TIME_LIMIT": f"{budget:g}",
              "TRACE_LEVEL": "2",
              "CANDIDATE_SET_TYPE": "DELAUNAY", "INITIAL_PERIOD": "100",
              "MAX_CANDIDATES": "5"}
    params.update({k: str(v) for k, v in (cell.get("params") or {}).items()})
    par = d / "run.par"
    par.write_text("".join(f"{k} = {v}\n" for k, v in params.items()))
    log = open(d / "solver.log", "wb")
    t0 = time.monotonic()
    p = subprocess.Popen(["taskset", "-c", str(core), str(LKH), str(par)],
                         stdout=log, stderr=subprocess.STDOUT,
                         start_new_session=True, cwd=str(d))
    return {"cell": cell, "inst": inst, "d": d, "p": p, "log": log,
            "t0": t0, "core": core, "budget": budget,
            "grace": float(cell.get("grace", 60.0))}


def finish(job):
    p, log, t0 = job["p"], job["log"], job["t0"]
    deadline = t0 + job["budget"] + job["grace"]
    killed = False
    while True:
        rc = p.poll()
        if rc is not None:
            break
        if time.monotonic() > deadline:
            try:
                os.killpg(os.getpgid(p.pid), signal.SIGKILL)
            except ProcessLookupError:
                pass
            p.wait()
            rc = -9
            killed = True
            break
        time.sleep(0.02)
    wall = time.monotonic() - t0
    log.close()
    cell, inst, d = job["cell"], job["inst"], job["d"]
    text = (d / "solver.log").read_text(errors="replace")
    m = RE_PREP.search(text)
    preproc = float(m.group(1)) if m else None
    trials = []
    for line in text.splitlines():
        m = RE_IMPROVE.match(line)
        if m:
            trials.append((int(m.group(1)), int(m.group(2)), 1, float(m.group(3))))
            continue
        m = RE_FLAT.match(line)
        if m and int(m.group(1)) > 0:
            trials.append((int(m.group(1)), int(m.group(2)), 0, float(m.group(3))))
    trials.sort(key=lambda r: r[0])
    # dedupe (an improving line is a trial; flat lines only for non-improving)
    best = None
    n_impr = 0
    for (tr, cost, impr, t) in trials:
        if best is None or cost < best:
            best = cost
            n_impr += 1
    final_cost = None
    if (d / "best.tour").exists():
        try:
            inst_obj = harness.parse_tsplib(inst)
            tour = harness.read_tour(d / "best.tour")
            ok, length, _ = harness.check_tour(inst_obj, tour)
            if ok:
                final_cost = length
                tdir = DATA / "tours" / inst.stem
                tdir.mkdir(parents=True, exist_ok=True)
                import shutil
                shutil.copy(d / "best.tour",
                            tdir / f"{cell['tag']}_seed{cell['seed']}.tsp")
        except Exception:
            pass
    return {"tag": cell["tag"], "instance": inst.stem, "n": 0,
            "budget": job["budget"], "seed": int(cell["seed"]),
            "wall_s": round(wall, 3), "killed": int(killed),
            "preproc_s": preproc, "n_trials": len(trials),
            "n_impr": n_impr, "best_trial_cost": best,
            "final_tour_cost": final_cost, "core": job["core"],
            "trials": trials}


def main() -> int:
    plan = json.loads(Path(sys.argv[1]).read_text())
    cells = plan["runs"]
    DATA.mkdir(parents=True, exist_ok=True)
    trace_rows, run_rows = [], []
    t_start = time.monotonic()
    i = 0
    while i < len(cells):
        batch = cells[i:i + 2]
        jobs = [spawn(c, [13, 14][j]) for j, c in enumerate(batch)]
        results = [finish(j) for j in jobs]
        for res in results:
            rid = f"{res['tag']}__{res['instance']}__B{res['budget']:g}__s{res['seed']}"
            inst_obj = None
            for (tr, cost, impr, t) in res["trials"]:
                trace_rows.append({"run_id": rid, "tag": res["tag"],
                                   "instance": res["instance"], "n": res["n"],
                                   "budget": res["budget"], "seed": res["seed"],
                                   "trial": tr, "cost": cost, "impr": impr,
                                   "time_s": t})
            rr = {k: res[k] for k in res if k != "trials"}
            rr["run_id"] = rid
            run_rows.append(rr)
            print(json.dumps({k: rr[k] for k in ("tag", "instance", "budget",
                                                 "seed", "preproc_s", "n_trials",
                                                 "n_impr", "best_trial_cost",
                                                 "wall_s", "killed")}), flush=True)
        i += 2
    write_csv(DATA / "traces.csv", trace_rows)
    write_csv(DATA / "runs.csv", run_rows)
    print(f"done {len(run_rows)} runs, {len(trace_rows)} trials "
          f"in {time.monotonic()-t_start:.1f}s")
    return 0


def write_csv(path: Path, rows: list[dict]) -> None:
    if not rows:
        return
    fields = list(rows[0].keys())
    for r in rows:
        for k in r:
            if k not in fields:
                fields.append(k)
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in fields})


if __name__ == "__main__":
    sys.exit(main())
