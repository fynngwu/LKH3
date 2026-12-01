#!/usr/bin/env python3
"""Independent re-measurement of baseline cells (audit route V).

Does NOT import tsp/harness.py.  Own runner, own parser, own verifier
(/tmp/v/verify.py).  Pinned via taskset to an assigned core; one process per
cell; samples child CPU time from /proc so that CPU-clock solver events can be
mapped back to real wall-clock times (this is how we test whether
`cost_at_budget` leaks post-budget improvements).

Usage:
    remeasure.py --solver lkh --cells cells.json --core 19 --out ...jsonl
    remeasure.py --solver eax --cells cells.json --core 20 --out ...jsonl
"""
from __future__ import annotations

import argparse
import json
import os
import re
import signal
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, "/tmp/v")
from verify import parse_instance, tour_from_tsplib, check  # noqa: E402

ROOT = Path("/home/wufy/projects/LKH3")
LKH = ROOT / "vendor" / "lkh3-official" / "LKH"
EAX = ROOT / "tsp" / "baselines" / "eax" / "build" / "GA-EAX-restart"
OUTDIR = Path("/tmp/v/re")

RE_PRE = re.compile(r"Preprocessing time = ([0-9.]+) sec")
RE_ASC = re.compile(r"Ascent time = ([0-9.]+) sec")
RE_STAT = {k: re.compile(rf"{re.escape(k)}\s*=\s*([0-9.]+)") for k in
           ("Cost.min", "Trials.avg", "Time.total")}
RE_EVENT = re.compile(
    r"^\s*(\*|Run)\s+(\d+):\s+Cost = (\d+)(?:_(\d+))?,.*?Time = ([0-9.]+) sec")
RE_TLE = re.compile(r"\*\*\* Time limit exceeded \*\*\*")

CLK = os.sysconf("SC_CLK_TCK")


def _proc_cpu(pid: int) -> float | None:
    try:
        with open(f"/proc/{pid}/stat") as f:
            parts = f.read().rsplit(")", 1)[1].split()
        # after comm: state=parts[0]; utime=parts[11], stime=parts[12]
        return (int(parts[11]) + int(parts[12])) / CLK
    except (FileNotFoundError, ProcessLookupError, IndexError):
        return None


def spawn_sampled(cmd: list[str], cwd: Path, log_path: Path, deadline_s: float):
    """Run cmd, sampling (wall, child_cpu) at ~10ms. Returns dict."""
    t0 = time.monotonic()
    samples = []
    killed = False
    with open(log_path, "wb") as log:
        p = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT,
                             cwd=str(cwd), start_new_session=True)
        rc = None
        while True:
            pid, status, ru = os.wait4(p.pid, os.WNOHANG)
            now = time.monotonic()
            if pid != 0:
                rc = os.waitstatus_to_exitcode(status)
                cpu = (ru.ru_utime + ru.ru_stime)
                samples.append((now - t0, cpu))
                break
            cpu = _proc_cpu(p.pid)
            if cpu is not None:
                samples.append((now - t0, cpu))
            if now - t0 > deadline_s:
                try:
                    os.killpg(os.getpgid(p.pid), signal.SIGKILL)
                except ProcessLookupError:
                    pass
                _, status, ru = os.wait4(p.pid, 0)
                rc = os.waitstatus_to_exitcode(status)
                cpu = ru.ru_utime + ru.ru_stime
                samples.append((now - t0, cpu))
                killed = True
                break
            time.sleep(0.01)
    wall = time.monotonic() - t0
    p.returncode = rc
    return {"wall_s": round(wall, 4), "cpu_s": round(samples[-1][1], 4),
            "rc": rc, "killed": killed, "samples": samples}


def cpu_to_wall(samples: list[list[float]], cpu: float) -> float | None:
    """First sampled wall time at which child CPU time reached >= cpu."""
    prev_w, prev_c = samples[0]
    for w, c in samples[1:]:
        if c >= cpu:
            if c == prev_c:
                return w
            f = (cpu - prev_c) / (c - prev_c)
            return prev_w + f * (w - prev_w)
        prev_w, prev_c = w, c
    return samples[-1][0]


def _read_par_tour(p: Path):
    return tour_from_tsplib(p) if p.exists() else []


def run_lkh(inst_path: Path, inst: dict, budget: float, seed: int, core: int,
            grace: float | None, extra: dict | None = None) -> dict:
    name = Path(inst_path).stem
    d = OUTDIR / "lkh" / name / f"{budget:g}s" / f"seed{seed}"
    d.mkdir(parents=True, exist_ok=True)
    out_tour = d / "best.tour"
    fin_tour = d / "final.tour"
    params = {"PROBLEM_FILE": str(inst_path.resolve()),
              "OUTPUT_TOUR_FILE": str(out_tour.resolve()),
              "TOUR_FILE": str(fin_tour.resolve()),
              "RUNS": "1", "SEED": str(seed), "TIME_LIMIT": f"{budget:g}",
              "TRACE_LEVEL": "1"}
    params.update({k: str(v) for k, v in (extra or {}).items()})
    par = d / "run.par"
    par.write_text("".join(f"{k} = {v}\n" for k, v in params.items()))
    grace = grace if grace is not None else max(2.0, 0.30 * budget)
    cmd = ["taskset", "-c", str(core), str(LKH), str(par)]
    sp = spawn_sampled(cmd, d, d / "solver.log", budget + grace)
    text = (d / "solver.log").read_text(errors="replace")
    rec = {"solver": "lkh", "instance": name, "n": inst["n"], "budget": budget,
           "seed": seed, "core": core, "grace": grace, "params": params,
           "wall_s": sp["wall_s"], "cpu_s": sp["cpu_s"], "rc": sp["rc"],
           "killed": sp["killed"], "n_samples": len(sp["samples"])}
    m = RE_PRE.search(text)
    rec["preproc_printed"] = float(m.group(1)) if m else None
    m = RE_ASC.search(text)
    rec["ascent_printed"] = float(m.group(1)) if m else None
    for k, r in RE_STAT.items():
        m = r.search(text)
        rec[k] = float(m.group(1)) if m else None
    rec["tle"] = bool(RE_TLE.search(text))
    events = []
    for line in text.splitlines():
        m = RE_EVENT.match(line)
        if m:
            events.append({"kind": m.group(1), "trial": int(m.group(2)),
                           "cost": int(m.group(3)), "t": float(m.group(5))})
    rec["events"] = events
    rec["n_events"] = len(events)
    # preprocessing *total* offset: total CPU - duration of the (single) run
    # For RUNS=1, the last "Run 1" event's t = whole search duration.
    run_t = [e["t"] for e in events if e["kind"] == "Run"]
    search_total = run_t[-1] if run_t else 0.0
    if rec.get("Time.total") is not None:
        rec["pre_total_est"] = round(rec["Time.total"] - search_total, 4)
    else:
        # total cpu from rusage includes process teardown; approximate
        rec["pre_total_est"] = round(max(0.0, sp["cpu_s"] - search_total), 4)
    # harness-style anytime: printed t compared against budget
    cab_h = None
    for e in events:
        if e["t"] <= budget + 1e-9:
            cab_h = e["cost"] if cab_h is None else min(cab_h, e["cost"])
    # correct wall-clock anytime: cumulative CPU at event = pre + t; map to wall
    pre = rec["pre_total_est"]
    cab_w = None
    for e in events:
        cpu_at = pre + e["t"]
        w = cpu_to_wall(sp["samples"], cpu_at)
        e["wall_est"] = round(w, 4) if w is not None else None
        if w is not None and w <= budget:
            cab_w = e["cost"] if cab_w is None else min(cab_w, e["cost"])
    rec["cab_harness"] = cab_h
    rec["cab_true_wall"] = cab_w
    # verified final tour (best.tour written on improvement, final.tour at end)
    for cand in (out_tour, fin_tour):
        tour = _read_par_tour(cand)
        if tour:
            ok, length, why = check(inst, tour)
            if ok:
                rec["tour_file"] = cand.name
                rec["final_cost"] = length
                rec["verified"] = True
                break
    rec.setdefault("final_cost", None)
    rec.setdefault("verified", False)
    return rec


def run_eax(inst_path: Path, inst: dict, budget: float, seed: int, core: int,
            pop: int = 100, offspring: int = 30, optimum: int = -1) -> dict:
    name = Path(inst_path).stem
    d = OUTDIR / "eax" / name / f"{budget:g}s" / f"seed{seed}"
    d.mkdir(parents=True, exist_ok=True)
    cutoff = int(round(budget))
    cmd = ["taskset", "-c", str(core), str(EAX), str(inst_path.resolve()),
           str(pop), str(offspring), str(optimum), str(cutoff), str(seed)]
    sp = spawn_sampled(cmd, d, d / "solver.log", deadline_s=budget + 180)
    text = (d / "solver.log").read_text(errors="replace")
    rec = {"solver": "eax", "instance": name, "n": inst["n"], "budget": budget,
           "seed": seed, "core": core, "cutoff": cutoff, "pop": pop,
           "offspring": offspring, "optimum_arg": optimum,
           "wall_s": sp["wall_s"], "cpu_s": sp["cpu_s"], "rc": sp["rc"],
           "killed": sp["killed"]}
    m = re.search(r"Total time: (\d+)", text)
    rec["total_time_printed"] = int(m.group(1)) if m else None
    m = re.search(r"bestval = (-?\d+), optimum = (-?\d+)", text)
    rec["reported_bestval"] = int(m.group(1)) if m else None
    rec["n_gen_lines"] = len(re.findall(r"^\d+:\t", text, re.M))
    rec["startup_overhead_cpu"] = (round(sp["cpu_s"] - rec["total_time_printed"], 3)
                                   if rec["total_time_printed"] is not None else None)
    # final tour: last "<n> <cost>" followed by n ids (same independent parser)
    lines = text.splitlines()
    tour = None
    for i, line in enumerate(lines):
        mm = re.match(r"^\s*(\d+)\s+(\d+)\s*$", line)
        if not mm:
            continue
        n = int(mm.group(1))
        for nxt in lines[i + 1:]:
            if not nxt.strip():
                continue
            toks = nxt.split()
            if len(toks) == n and all(t.lstrip("-").isdigit() for t in toks):
                tour = [int(t) for t in toks]
            break
    rec["final_cost"] = None
    rec["verified"] = False
    if tour is not None:
        ok, length, why = check(inst, tour)
        rec["verified"] = ok
        rec["verify_note"] = why
        rec["final_cost"] = length
    return rec


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--solver", required=True, choices=["lkh", "eax"])
    ap.add_argument("--cells", required=True)
    ap.add_argument("--core", type=int, required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    cells = json.loads(Path(args.cells).read_text())
    outp = Path(args.out)
    for cell in cells:
        inst_path = ROOT / cell["path"] if not Path(cell["path"]).is_absolute() else Path(cell["path"])
        inst = parse_instance(inst_path)
        t0 = time.time()
        if args.solver == "lkh":
            rec = run_lkh(inst_path, inst, float(cell["budget"]), int(cell["seed"]),
                          args.core, cell.get("grace"), cell.get("params"))
        else:
            rec = run_eax(inst_path, inst, float(cell["budget"]), int(cell["seed"]),
                          args.core, cell.get("pop", 100), cell.get("offspring", 30),
                          cell.get("optimum", -1))
        rec["elapsed_outer_s"] = round(time.time() - t0, 2)
        with outp.open("a") as f:
            f.write(json.dumps(rec) + "\n")
        print(json.dumps({k: rec[k] for k in rec if k not in ("events", "samples", "params")}),
              flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
