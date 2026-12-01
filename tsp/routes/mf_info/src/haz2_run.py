#!/usr/bin/env python3
"""M-F block 3: LKH-3 fixed-T trace cells for the causal hazard study (EXT1-06).

Differences from src/gen_traces.py (predecessor), all of them required for a
*valid* fixed-T cell (see research/routes/MF/HANDOFF.md items 1-5):

  * MAX_TRIALS is set EXPLICITLY (= 2000 = 2n) so the cell is not censored by
    TIME_LIMIT; TIME_LIMIT is generous and is watched: a run that hits it is
    flagged `censored=1` and excluded from held-out log-loss (it would otherwise
    truncate the trial sequence at a random, solver-dependent point).
  * STOP_AT_OPTIMUM = NO (LKH default is YES; if `OPTIMUM` were ever set in the
    instance file a run could stop early - see FindTour.c:94 - which would make
    T seed-dependent and silently a-causal).
  * core is a parameter (default 12, the M-F pinned core); one process at a time.
  * per-trial (trial, cost, improves) is written by streaming the log, so an
    interrupted batch still leaves the traces on disk (the predecessor lost them).

Cell file: data/logs/<tag>/<instance>/seed<S>/{run.par,solver.log,best.tour}

Usage:
  taskset -c 12 .venv/bin/python tsp/routes/mf_info/src/haz2_run.py plan_haz2.json
"""
from __future__ import annotations

import json
import math
import os
import re
import signal
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve()
ROOT = HERE.parents[4]
LKH = ROOT / "vendor" / "lkh3-official" / "LKH"
MF = ROOT / "tsp" / "routes" / "mf_info"
DATA = MF / "data"
sys.path.insert(0, str(ROOT / "tsp"))
import harness  # noqa: E402

RE_LINE = re.compile(r"^(?P<star>\*| {2})(?P<t>\d{1,}): Cost = (?P<c>-?\d+).*?Time = (?P<tm>[0-9.]+) sec")
RE_PREP = re.compile(r"Preprocessing time = ([0-9.]+) sec")


def inst_path(name: str) -> Path:
    p = Path(name)
    if p.exists():
        return p.resolve()
    for s in harness.suite_instances():
        if s["name"] == name:
            return Path(s["path"]).resolve()
    raise SystemExit(f"unknown instance {name}")


def run_one(cell: dict) -> dict:
    tag, seed = cell["tag"], int(cell["seed"])
    inst = inst_path(cell["instance"])
    budget = float(cell["budget"])
    maxt = int(cell.get("max_trials", 2000))
    core = int(cell.get("core", 12))
    d = DATA / "logs" / tag / inst.stem / f"seed{seed}"
    d.mkdir(parents=True, exist_ok=True)
    for f in ("best.tour",):
        try:
            (d / f).unlink()
        except FileNotFoundError:
            pass
    params = {
        "PROBLEM_FILE": str(inst),
        "OUTPUT_TOUR_FILE": str((d / "best.tour").resolve()),
        "RUNS": "1", "SEED": str(seed),
        "TIME_LIMIT": f"{budget:g}", "MAX_TRIALS": str(maxt),
        "TRACE_LEVEL": "2", "STOP_AT_OPTIMUM": "NO",
        "CANDIDATE_SET_TYPE": "DELAUNAY", "INITIAL_PERIOD": "100",
        "MAX_CANDIDATES": "5",
    }
    params.update({k: str(v) for k, v in (cell.get("params") or {}).items()})
    par = d / "run.par"
    par.write_text("".join(f"{k} = {v}\n" for k, v in params.items()))
    t0 = time.monotonic()
    with open(d / "solver.log", "wb") as log:
        p = subprocess.Popen(["taskset", "-c", str(core), str(LKH), str(par)],
                             stdout=log, stderr=subprocess.STDOUT,
                             start_new_session=True, cwd=str(d))
        killed = False
        while p.poll() is None:
            if time.monotonic() - t0 > budget * 1.5 + 120:
                try:
                    os.killpg(os.getpgid(p.pid), signal.SIGKILL)
                except ProcessLookupError:
                    pass
                p.wait()
                killed = True
                break
            time.sleep(0.05)
    wall = time.monotonic() - t0
    text = (d / "solver.log").read_text(errors="replace")
    rows = []
    for line in text.splitlines():
        m = RE_LINE.match(line)
        if m:
            rows.append((int(m.group("t")), int(m.group("c")), 1 if m.group("star") == "*" else 0))
    rows.sort(key=lambda r: r[0])
    # the log has NO header line, so trial 1 is printed without an index; the
    # trace starts at index 2.  Re-align: an unindexed first "Cost = ..." line
    # (before the first "  2:") is trial 1.
    first_idx = rows[0][0] if rows else None
    off = 1 if first_idx == 2 else 0
    with open(d / "trials.csv", "w") as f:
        f.write("trial,cost,impr,offset\n")
        for (t, c, i) in rows:
            f.write(f"{t},{c},{i},{off}\n")
    final_cost = None
    if (d / "best.tour").exists() and (d / "best.tour").stat().st_size > 0:
        try:
            obj = harness.parse_tsplib(inst)
            tour = harness.read_tour(d / "best.tour")
            ok, length, _ = harness.check_tour(obj, tour)
            if ok:
                final_cost = int(round(length))
                tdir = DATA / "tours" / inst.stem
                tdir.mkdir(parents=True, exist_ok=True)
                tdir.joinpath(f"{tag}_seed{seed}.tsp").write_text(
                    (d / "best.tour").read_text())
        except Exception as exc:  # pragma: no cover
            print(f"[warn] tour check failed {d}: {exc}", flush=True)
    m = RE_PREP.search(text)
    censored = 1 if "*** Time limit exceeded ***" in text else 0
    n_trials = len(rows)
    best = min((r[1] for r in rows), default=None)
    n_impr = sum(r[2] for r in rows)
    rec = {"tag": tag, "instance": inst.stem, "n": int(cell.get("n", 0)) or None,
           "budget": budget, "seed": seed, "max_trials": maxt, "core": core,
           "wall_s": round(wall, 3), "killed": int(killed), "censored": censored,
           "preproc_s": float(m.group(1)) if m else None,
           "n_trials": n_trials, "n_impr": n_impr, "best_trial_cost": best,
           "final_tour_cost": final_cost, "trial_index_offset": off,
           "params": cell.get("params") or {},
           "run_id": f"{tag}__{inst.stem}__s{seed}"}
    (d / "run.json").write_text(json.dumps(rec, indent=1))
    return rec


def write_csv(path: Path, rows: list[dict]) -> None:
    if not rows:
        return
    fields: list[str] = []
    for r in rows:
        for k in r:
            if k not in fields:
                fields.append(k)
    with open(path, "w", newline="") as f:
        f.write(",".join(fields) + "\n")
        for r in rows:
            f.write(",".join(json.dumps(r.get(k)) if isinstance(r.get(k), (dict, list))
                             else ("" if r.get(k) is None else str(r.get(k)))
                             for k in fields) + "\n")


def main(argv=None) -> int:
    argv = argv or sys.argv[1:]
    plan = json.loads(Path(argv[0]).read_text())
    cells = plan["runs"]
    out_runs = Path(plan.get("out_runs", DATA / "haz2_runs.csv"))
    out_traces = Path(plan.get("out_traces", DATA / "haz2_traces.csv"))
    recs = []
    t0 = time.monotonic()
    for i, cell in enumerate(cells):
        rid = f"{cell['tag']}__{cell['instance']}__s{cell['seed']}"
        rj = DATA / "logs" / cell["tag"] / Path(cell["instance"]).stem / f"seed{cell['seed']}" / "run.json"
        if rj.exists() and cell.get("resume", False):
            rec = json.loads(rj.read_text())
        else:
            rec = run_one(cell)
        recs.append(rec)
        print(f"[{i+1}/{len(cells)}] {rid}: T={rec['n_trials']} impr={rec['n_impr']} "
              f"best={rec['best_trial_cost']} wall={rec['wall_s']:.1f}s "
              f"cens={rec['censored']} killed={rec['killed']}", flush=True)
    write_csv(out_runs, recs)
    # traces csv (stream-friendly, rebuilt from the per-run trials.csv files)
    with open(out_traces, "w") as f:
        f.write("run_id,tag,instance,seed,trial,cost,impr\n")
        for rec in recs:
            d = DATA / "logs" / rec["tag"] / rec["instance"] / f"seed{rec['seed']}" / "trials.csv"
            if not d.exists():
                continue
            off = rec.get("trial_index_offset") or 0
            for k, line in enumerate(d.read_text().splitlines()[1:]):
                t, c, im, _ = line.split(",")
                f.write(f"{rec['run_id']},{rec['tag']},{rec['instance']},{rec['seed']},"
                        f"{int(t)-off},{c},{im}\n")
    print(f"done {len(recs)} runs in {time.monotonic()-t0:.1f}s -> {out_runs}, {out_traces}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
