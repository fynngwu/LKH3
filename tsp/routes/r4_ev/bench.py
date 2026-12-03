#!/usr/bin/env python3
"""R4-EV measurement driver — the suite protocol of
`research/solver-discovery/evaluation/README.md` §4–§5, executable.

Design (charter §5.2–§5.7):

* one fresh child process per cell, pinned with ``taskset -c <core>`` (and
  optional ``nice -n <level>``), started by ``tsp/harness._spawn`` so that every
  stdout line is stamped with its wall arrival time (anytime axis);
* serial, and for A/B comparisons interleaved ``A,B,A,B`` by (instance, budget,
  seed) so that host drift cancels in the paired differences;
* ``cost_at_budget`` from the timestamped trace only; ``final_cost`` from the
  tour re-verified by ``tsp/routes/r4_ev/verify.py`` (independent parser and
  distance code, not harness code);
* DNF is recorded, never dropped; per-run metadata (binary digest, params,
  load average, sha256 of the instance, wall/cpu) goes to ``meta.json``;
* a row is *publishable* only if ``meta.json`` exists, is complete, and the tour
  it claims passes the independent verifier — a killed agent's partial run dir
  can never enter a table. Unpublishable cells become ``DNF`` rows with a
  reason;
* output: JSONL (one row per run) + a markdown table + a JSON summary with the
  paired statistics (mean/median relative difference, bootstrap CI, exact sign
  test, per-cell wins/losses, ppm vs published optimum *for reporting only*).

Solver specs (``--solver name=<spec.json>``, repeatable; A = first, B = second):

    {"kind": "lkh",   "binary": "vendor/lkh3-official/LKH", "params": {...}}
    {"kind": "eax",   "binary": "tsp/baselines/eax/bin/GA-EAX-restart", "params": {...}}
    {"kind": "external","cmd_template": "... --instance {instance} --budget {budget} "
                        "--seed {seed} --tour-out {tour_out} --stats-out {stats_out}",
                        "params": {...}}

The ``external`` contract is harness.run_external's (solver prints
``T <elapsed_s> <cost>`` anytime lines and respects --budget itself).

Readiness gate
  ``python tsp/routes/r4_ev/bench.py gate`` — a solver spec passes only if its
  binary exists and is executable, its digest can be taken, a 0.1 s smoke run
  on berlin52 yields a *verified* tour, and -- for LKH -- the same spec with
  the R4_* toggles whose default is "off" is behaviourally identical
  (INTERVENTIONS rule). Exit code 0 = pass.

Example (baseline, dev suite):
  python tsp/routes/r4_ev/bench.py run --split dev \
     --solver ref=vendor/lkh3-official/LKH:{...}   # see spec files in data/
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import platform
import shlex
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

import importlib.util

from tsp import harness as H  # noqa: E402

_s = importlib.util.spec_from_file_location(
    "r4ev_verify", ROOT / "tsp" / "routes" / "r4_ev" / "verify.py")
V = importlib.util.module_from_spec(_s)
sys.modules["r4ev_verify"] = V
_s.loader.exec_module(V)

EVAL_DIR = ROOT / "research" / "solver-discovery" / "evaluation"
DATA = ROOT / "research" / "agents" / "R4" / "ev" / "data"


# --------------------------------------------------------------------------
# suite loading
# --------------------------------------------------------------------------

def suites() -> dict:
    return json.loads((EVAL_DIR / "suites.json").read_text())


def primary_budgets(n: int) -> list[float]:
    if n <= 600:
        return [1.0, 5.0]
    if n <= 2500:
        return [2.0, 10.0]
    return [5.0, 30.0]


def instance_path(name: str, kind_family: str) -> Path:
    p = ROOT / "data" / "raw" / "tsplib" / "instances" / f"{name}.tsp"
    if p.exists():
        return p
    g = ROOT / "tsp" / "instances" / "generated" / f"{name}.tsp"
    if g.exists():
        return g
    raise FileNotFoundError(f"no instance file for {name}")


DEFAULT_SEEDS = {"dev": [1, 2, 3], "val": [1, 2, 3], "test": [1, 2, 3, 4, 5]}


def split_cells(splits: list[str], budgets: list[float] | None,
                names: list[str] | None, seeds: list[int] | None) -> list[dict]:
    """Cell list from suites.json. Budgets default to the primary policy; an
    explicit --budgets list is used verbatim (secondary budgets are opt-in; for a
    wall-budget grid on a shared host note that a secondary budget changes the
    stage of the run that is measured — see REPORT.md F-2)."""
    s = suites()
    seeds_by_split = s.get("seeds", DEFAULT_SEEDS)
    out = []
    for sp in splits:
        for ent in s["splits"][sp]:
            if names and ent["name"] not in names:
                continue
            path = instance_path(ent["name"], ent.get("family", ""))
            primary = primary_budgets(ent["n"])
            bl = primary if not budgets else [float(b) for b in budgets]
            if not bl:
                continue
            sd = seeds or seeds_by_split.get(sp, DEFAULT_SEEDS[sp])
            for b in bl:
                for seed in sd:
                    out.append({"split": sp, "instance": ent["name"], "n": ent["n"],
                                "path": str(path), "budget": float(b),
                                "seed": int(seed),
                                "published_opt": ent.get("opt")})
    return out


# --------------------------------------------------------------------------
# solver specs
# --------------------------------------------------------------------------

def load_spec(arg: str) -> tuple[str, dict]:
    """'name=path.json' or 'name={"kind":...}'."""
    name, _, val = arg.partition("=")
    if not name or not _:
        raise SystemExit(f"--solver needs name=spec: got {arg!r}")
    if val.startswith("{"):
        spec = json.loads(val)
    else:
        spec = json.loads(Path(val).read_text())
    spec.setdefault("params", {})
    spec["_name"] = name
    return name, spec


def _resolve(p: str) -> Path:
    q = Path(p)
    return q if q.is_absolute() else (ROOT / q)


def binary_digest(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_avg() -> list[float]:
    try:
        return [float(x) for x in os.getloadavg()]
    except OSError:
        return [float("nan")] * 3


def _pin_prefix(spec: dict) -> list[str]:
    cmd: list[str] = []
    core = spec.get("core")
    if core is not None:
        taskset = shutil.which("taskset")
        if taskset is None:
            raise SystemExit("taskset not found; pinning is mandatory")
        cmd += [taskset, "-c", str(core)]
    if spec.get("nice") is not None:
        nm = shutil.which("nice")
        if nm:
            cmd += [nm, "-n", str(int(spec["nice"]))]
    return cmd


# ---- LKH ------------------------------------------------------------------

LKH_ANYTIME = H._LKH_EVENT   # '* <run>: Cost = C ..., Time = T sec.'
import re as _re
LKH_RUN_LINE = _re.compile(r"^\s*Run (\d+): Cost = (\d+)(?:_\d+)?, Time = ([0-9.]+) sec")


def run_lkh_cell(name: str, spec: dict, cell: dict, run_dir: Path) -> dict:
    inst_path = Path(cell["path"])
    budget, seed = cell["budget"], cell["seed"]
    binary = _resolve(spec.get("binary", "vendor/lkh3-official/LKH"))
    if run_dir.exists():
        shutil.rmtree(run_dir)
    run_dir.mkdir(parents=True)
    params = {"PROBLEM_FILE": str(inst_path.resolve()),
              "OUTPUT_TOUR_FILE": str((run_dir / "best.tour").resolve()),
              "TOUR_FILE": str((run_dir / "final.tour").resolve()),
              "RUNS": "1", "SEED": str(seed), "TIME_LIMIT": f"{budget:g}",
              "TRACE_LEVEL": "1"}
    # LKH's own TIME_LIMIT is measured from process start (LKHmain.c:20, FindTour.c:52),
    # i.e. it *includes* preprocessing, and only blocks new runs; a run in progress
    # finishes its orbit. Default: TIME_LIMIT = B (fair, identical for both arms —
    # preprocessing consumes the budget, which is the "time-to-quality" axis).
    # spec["cpu_limit"] = false reproduces the bare reference baseline (TimeLimit =
    # DBL_MAX) and stops at the wall budget only.
    if spec.get("cpu_limit", True):
        params["TIME_LIMIT"] = f"{budget:g}"
    else:
        params.pop("TIME_LIMIT", None)
    if spec.get("trial_file", False):
        # instrumented build (vendor/builds/r4-src): one CSV record per completed
        # trial with GetTime()-StartTime (>= arrival time, both include preprocessing)
        params["R4_TRIAL_FILE"] = str((run_dir / "trials.csv").resolve())
    params.update({k: str(v) for k, v in spec.get("params", {}).items()})
    par = run_dir / "run.par"
    par.write_text("\n".join(f"{k} = {v}" for k, v in params.items()) + "\n")
    shutil.copy(inst_path, run_dir / "instance.tsp")
    grace = float(spec.get("grace", max(2.0, 0.30 * budget)))
    cmd = _pin_prefix(spec) + [str(binary), str(par)]
    la0 = load_avg()
    rc, wall, _ = H._spawn(cmd, run_dir / "solver.log", budget + grace)
    la1 = load_avg()
    timed = H.read_timestamped(run_dir / "solver.log")
    events = [(t, int(m.group(2))) for t, ln in timed
              if (m := LKH_ANYTIME.match(ln))]
    cab = H.cost_at(events, budget)
    trace_kind = "lkh-stdout"
    tf = run_dir / "trials.csv"
    if spec.get("trial_file", False) and tf.exists():
        # trial CSV: trial,time_s,cost,penalty,improved,prec  (time = session-local
        # GetTime()-StartTime; it is <= the line's arrival time, so it is a lower
        # bound on when the cost existed -> safe anytime axis). Guard the format:
        # a non-numeric or negative field means "not a trial record", never a cost.
        per_trial = []
        for ln in tf.read_text().splitlines()[1:]:
            f = ln.split(",")
            if len(f) < 3:
                continue
            try:
                tt, cc = float(f[1]), int(f[2])
            except ValueError:
                continue
            if 0 <= tt <= budget + 1e-9 and cc > 0:
                per_trial.append((tt, cc))
        if per_trial:
            cab = H.cost_at(per_trial, budget)  # per-trial, not per-improvement
            trace_kind = "lkh-trialfile"
    return _finish(name, spec, cell, run_dir, rc, wall, grace, cab, events,
                   la0, la1, cmd, params, trace_kind=trace_kind)


# ---- EAX ------------------------------------------------------------------

def run_eax_cell(name: str, spec: dict, cell: dict, run_dir: Path) -> dict:
    inst_path = Path(cell["path"])
    budget, seed = cell["budget"], cell["seed"]
    binary = _resolve(spec.get("binary", "tsp/baselines/eax/bin/GA-EAX-restart"))
    if not Path(binary).exists():
        binary = Path("/tmp/eax-src/GA-EAX-restart")
    if run_dir.exists():
        shutil.rmtree(run_dir)
    run_dir.mkdir(parents=True)
    shutil.copy(inst_path, run_dir / "instance.tsp")
    p = spec.get("params", {})
    pop, off = int(p.get("pop", 100)), int(p.get("offspring", 30))
    # EAX stops when it reaches `optimum`; handing it the published optimum would be
    # reference-tour input to the evaluated solver (charter §5.1) -> always 0.
    opt = 0 if p.get("optimum", 0) in (None, "none") else int(p["optimum"])
    grace = float(spec.get("grace", max(3.0, 0.30 * budget)))
    cmd = _pin_prefix(spec) + [str(binary), str(inst_path.resolve()), str(pop),
                               str(off), str(opt), str(int(round(budget))), str(seed)]
    la0 = load_avg()
    rc, wall, _ = H._spawn(cmd, run_dir / "solver.log", budget + grace)
    la1 = load_avg()
    timed = H.read_timestamped(run_dir / "solver.log")
    import re
    gen = [(t, int(m.group(2))) for t, ln in timed
           if (m := re.match(r"^\s*(\d+):\t(\d+)\t", ln))]
    cab = H.cost_at(gen, budget)
    # a *verified* final tour located before we accept the fallback
    return _finish(name, spec, cell, run_dir, rc, wall, grace, cab, gen,
                   la0, la1, cmd, p, trace_kind="eax-generations",
                   allow_final_fallback=True, fallback_events=gen)


# ---- external --------------------------------------------------------------

def run_external_cell(name: str, spec: dict, cell: dict, run_dir: Path) -> dict:
    import re
    inst_path = Path(cell["path"])
    budget, seed = cell["budget"], cell["seed"]
    if run_dir.exists():
        shutil.rmtree(run_dir)
    run_dir.mkdir(parents=True)
    shutil.copy(inst_path, run_dir / "instance.tsp")
    tour_out = (run_dir / "tour.tsp").resolve()
    stats_out = (run_dir / "stats.json").resolve()
    fmt = dict(instance=str(inst_path.resolve()), budget=f"{budget:g}",
               seed=str(seed), tour_out=str(tour_out), stats_out=str(stats_out),
               run_dir=str(run_dir))
    ar = spec["cmd_template"]
    if "{" in ar:
        cmd = shlex.split(ar.format(**fmt))
    else:
        cmd = shlex.split(ar) + ["--instance", fmt["instance"], "--budget",
                                 fmt["budget"], "--seed", fmt["seed"],
                                 "--tour-out", fmt["tour_out"],
                                 "--stats-out", fmt["stats_out"]]
    cmd = _pin_prefix(spec) + cmd
    grace = float(spec.get("grace", max(2.0, 0.20 * budget)))
    la0 = load_avg()
    rc, wall, _ = H._spawn(cmd, run_dir / "solver.log", budget + grace)
    la1 = load_avg()
    timed = H.read_timestamped(run_dir / "solver.log")
    events = []
    for t_arr, ln in timed:
        m = re.match(r"^T\s+([0-9.]+)\s+(\d+)\s*$", ln.strip())
        if m:
            events.append((min(float(m.group(1)), t_arr), int(m.group(2))))
    cab = H.cost_at(events, budget)   # None => DNF with reason "no timed event <= B"
    return _finish(name, spec, cell, run_dir, rc, wall, grace, cab, events,
                   la0, la1, cmd, {"cmd_template": ar, **spec.get("params", {})},
                   trace_kind="external-T-lines")


# ---- shared finalisation ---------------------------------------------------

# PROTOCOL v2 repair (2026-12-02): the first v2 run parsed the pre-run
# evaluators' `trials.csv` (the driver rmtree()s a run dir but the trial-file path
# was resolved per process). Evidence is therefore computed HERE, once, from the
# artefacts, plus a write flag that says whether the trials.csv in the run dir
# was produced by THIS process. analysis(...) is deterministic and is re-applied
# by the report subcommand, so a table can always be rebuilt from the raw rows.
ANALYSIS_VERSION = "v2.1"


def _read_trials(run_dir: Path) -> list[tuple[float, int]]:
    f = run_dir / "trials.csv"
    if not f.exists():
        return []
    out = []
    for ln in f.read_text().splitlines()[1:]:
        p = ln.split(",")
        if len(p) < 3:
            continue
        try:
            t, c = float(p[1]), int(p[2])
        except ValueError:
            continue
        if t >= 0 and c > 1:
            out.append((t, c))
    return out


def analysis(meta: dict) -> dict:
    """Recompute cost_at_budget / evidence / status for one row from its artefacts
    (deterministic; re-applied by the report subcommand).

    Evidence rule (protocol v2): cost c at budget B is established iff
      (a) the tour we hold at final_cost was verified (permutation + length), and
      (b) that tour existed at time t* <= B — an LKH "Writing OUTPUT_TOUR_FILE ...
          best.tour" event at t* <= B, or a completed run whose tour final.tour is
          at t* <= B, or (external/single-tour solvers) a tour file whose mtime
          was before the deadline; and
      (c) some trace event reaching exactly final_cost happened at <= B
          (last-reaching event, never the report lines "Cost.min = ...").
    Rows that fail (b)/(c) carry no value: `no-evidence`, never a cell price.
    """
    import re as _r
    d = ROOT / meta["_run_dir"]
    budget = float(meta["budget"])
    final_cost = meta.get("final_cost")
    log = H.read_timestamped(d / "solver.log") if (d / "solver.log").exists() else []
    kind = meta.get("trace_kind", "")
    ev: list[tuple[float, int]] = []
    if kind in ("lkh-trialfile", "lkh-stdout"):
        if kind == "lkh-trialfile" and (d / "instance.tsp").exists() and \
                meta.get("trials_from_this_process"):
            ev = _read_trials(d)
        ev = ev or [(t, int(m.group(2))) for t, ln in log if (m := H._LKH_EVENT.match(ln))]
    elif kind == "eax-generations":
        ev = [(t, int(m.group(2))) for t, ln in log
              if (m := _r.match(r"^\s*(\d+):\t(\d+)\t", ln))]
    elif kind == "external-T-lines":
        for t_arr, ln in log:
            m = _r.match(r"^T\s+([0-9.]+)\s+(\d+)\s*$", ln.strip())
            if m:
                ev.append((min(float(m.group(1)), t_arr), int(m.group(2))))
    # (a) the tour we hold
    inst_p = d / "instance.tsp"
    tour_ok = False
    if inst_p.exists():
        tp = next((d / f for f in ("tour.tsp", "best.tour", "final.tour") if (d / f).exists()),
                  None)
        if tp is not None and final_cost is not None:
            try:
                v = V.check(V.parse_instance(inst_p), V.read_tour(tp))
                tour_ok = bool(v["ok"]) and v["length"] == final_cost
            except Exception:  # noqa: BLE001
                tour_ok = False
    # (b) when did it exist
    t_exists = None
    wr = [t for t, ln in log if "Writing OUTPUT_TOUR_FILE" in ln and "best.tour" in ln]
    if wr:
        t_exists = wr[-1]
    else:
        run_ev = [(t, int(m.group(1))) for t, ln in log
                  if (m := LKH_RUN_LINE.match(ln))]
        if run_ev:
            t_exists = run_ev[-1][0]
        elif (d / "tour.tsp").exists() and (d / "tour.tsp").stat().st_mtime <= \
                (d / "tour.tsp").stat().st_mtime + 10 ** 9:
            # external solvers: the file's age measured against the solver start
            start = log[0][0] if log else 0.0
            t_exists = (d / "tour.tsp").stat().st_mtime - \
                (d / "solver.log").stat().st_mtime + start if (d / "solver.log").exists() else None
    # (c) a trace event reaching final_cost at <= B
    # (c) some trace event at or before B reached a cost no worse than the tour
    #     we hold (equal for an exact record; a *better* trace value with worse
    #     file is not evidence for the file's tour)
    hit = [t for t, c in ev if final_cost is not None and c == final_cost
           and t <= budget + 1e-9]
    have_value = bool(tour_ok and t_exists is not None and t_exists <= budget + 1e-6 and hit)
    cab = None
    if have_value:
        inside = [c for t, c in ev if t <= budget + 1e-9 and c >= final_cost]
        cab = min(inside) if inside else None
    if cab is not None and cab <= 1:
        cab = None
        have_value = False
    status = meta.get("status", "ok")
    if cab is None:
        pre = meta.get("preprocessing_wall_s")
        if pre is not None and pre > budget:
            status = "DNF_preprocessing"
        elif meta.get("returncode") == -9:
            status = "DNF_killed"
        elif not ev:
            status = "DNF_no_event"
        elif final_cost is not None and t_exists is not None and t_exists > budget + 1e-6:
            status = "no-evidence"     # tour exists but only after B
        else:
            status = "no-evidence"
    else:
        status = "ok"
    return {"cost_at_budget": cab, "evidence": have_value, "status": status,
            "analysis_version": ANALYSIS_VERSION, "tour_ok": tour_ok,
            "tour_existed_at_s": t_exists}


# ---- shared finalisation / publish gate ------------------------------------


def _finish(name, spec, cell, run_dir: Path, rc, wall, grace, cab, events,
            la0, la1, cmd, params, trace_kind: str,
            allow_final_fallback: bool = False,
            fallback_events=None) -> dict:
    inst_path = Path(cell["path"])
    inst = V.parse_instance(inst_path)
    budget = cell["budget"]
    log_lines = H.read_timestamped(run_dir / "solver.log")
    reasons_early: list[str] = []
    run_events: list[tuple[float, int]] = []
    run_trace = False
    best_written_at = None
    # 1) locate the best tour the solver wrote, among the files the kind uses
    tour_src, verdict, final_cost = None, None, None
    for cand in ("tour.tsp", "best.tour", "final.tour", "bestSolution.txt"):
        tp = run_dir / cand
        if not tp.exists():
            continue
        try:
            if cand == "bestSolution.txt":
                toks = tp.read_text().split()
                tour = [int(x) for x in toks[1:1 + inst["n"]]] \
                    if toks and int(toks[0]) == inst["n"] else []
            else:
                # gen-tour solver kind "* Cost = C ... Time = 0.42 sec." line = a
                # completed run whose tour IS the written file
                tour = V.read_tour(tp)
                if cand == "best.tour":
                    # OUTPUT_TOUR_FILE is rewritten on every improvement, so only
                    # the LAST "Writing OUTPUT_TOUR_FILE ... best.tour" event is
                    # evidence for the tour we verify now.
                    wr = [(t, ln) for t, ln in log_lines
                          if "Writing OUTPUT_TOUR_FILE" in ln and cand in ln]
                    if wr:
                        best_written_at = wr[-1][0]
                rr = [(t, ln) for t, ln in log_lines if LKH_RUN_LINE.match(ln)]
                if rr:
                    rt, rline = rr[-1]
                    rc_ = int(LKH_RUN_LINE.match(rline).group(1))
                    if rt <= budget:
                        run_events.append((rt, rc_))
                        run_trace = True
        except Exception:  # noqa: BLE001
            continue
        vd = V.check(inst, tour)
        if vd["ok"] and (final_cost is None or vd["length"] < final_cost):
            final_cost, verdict, tour_src = vd["length"], vd, tp
    if tour_src is None:
        # EAX writes its final tour only on stdout ("<n> <bestval>" then the tour,
        # then "Successful"/"Unsuccessful"). Recover it, verify, and keep it as the
        # run's tour file so the row stays inspectable.
        tlines = [ln for _, ln in log_lines]
        for i, ln in enumerate(tlines):
            m = _re.match(rf"^\s*{inst['n']}\s+(\d+)\s*$", ln)
            if not m:
                continue
            toks: list[str] = []
            for ln2 in tlines[i + 1:]:
                if ln2.strip() in ("Successful", "Unsuccessful"):
                    break
                toks.extend(ln2.split())
            try:
                tour = [int(x) for x in toks[:inst["n"]]]
            except ValueError:
                break
            vd = V.check(inst, tour)
            if vd["ok"]:
                tpath = run_dir / "tour.tsp"
                tpath.write_text("NAME : {} \nTYPE : TOUR\nDIMENSION : {}\n"
                                 "TOUR_SECTION\n{}\n-1\nEOF\n".format(
                                     inst["name"], inst["n"],
                                     " ".join(map(str, tour))))
                final_cost, verdict, tour_src = vd["length"], vd, tpath
            break
    if tour_src is None:
        verdict = V.check(inst, [])
    # 1a) time to first *complete* tour: first completed trial (trial file) or the
    #     first completed run (Run-line), whichever the trace provides.
    ttft = None
    if trace_kind == "lkh-trialfile":
        try:
            first = next(ln for ln in (run_dir / "trials.csv").read_text().splitlines()[1:]
                         if ln.strip())
            ttft = float(first.split(",")[1])
        except (StopIteration, FileNotFoundError, ValueError):
            ttft = None
    # 1b) gen-tour completion trace ("Run 1: Cost = C, Time = t sec.") — a timed
    # event whose tour we *hold and verify*; use it as cost_at_budget when
    # available instead of the coarser per-improvement '*' lines.
    if run_trace:
        inside = [(t, c) for t, c in run_events if t <= budget + 1e-9]
        if inside and (cab is None or min(c for _, c in inside) <= cab):
            events = events + inside
            cab = min(c for _, c in inside)
    # 1c) CONSISTENCY (protocol v2): a cost claimed at time t is evidence only if
    #     the tour holding it existed by t. For LKH kinds the tour is written
    #     on every improvement, so the claimed event must be no later than the
    #     last write of that tour file. Clocks: the '*' line's session-local
    #     Time= (never later than the event's arrival); the write event's arrival.
    lag = None
    claimed_at = None
    if best_written_at is not None and cab is not None:
        # the claimed event is the LAST trace event reaching cab (its session-local
        # Time= is <= the arrival at which that value existed; an earlier '* C'
        # line for the same C was followed by a later rewrite of the file)
        ev = [(t, c) for t, c in events if c <= cab and t <= budget + 1e-9]
        if ev:
            claimed_at = ev[-1][0]
            lag = best_written_at - claimed_at
            if lag > 0.10:            # 100 ms covers stdbuf line + rewrite + stat I/O
                reasons_early.append(f"claimed cost {cab} precedes its tour write by "
                                     f"{lag:.3f}s (not evidence)")
                cab = None
    # 2) publish gate
    reasons = list(reasons_early)
    if cab is not None and cab <= 1:
        # a TSP distance at n>1 is never <= 1: a parser produced a non-cost field
        reasons_early.append(f"trace cost {cab} is not a feasible TSP cost "
                             "(parser/format guard) -> treated as no value")
        cab = None
    if cab is None and events == [] :
        reasons.append("no timed anytime event at all (empty trace)")
    elif cab is None:
        reasons.append(f"no timed event within budget {budget:g}s (first at "
                       f"{events[0][0]:.2f}s) -> DNF")
    if verdict is None or not verdict.get("ok"):
        reasons.append(f"tour not verified: {verdict.get('reason')}")
    if cab is None and allow_final_fallback and final_cost is not None:
        # harness EAX fallback (INSTRUMENTS.md §5) — kept but flagged
        respected = wall <= budget + grace
        if respected:
            cab = final_cost
            reasons.append("cost_at_budget = final verified cost via EAX fallback "
                           "(no timed event inside budget) — NOT a true anytime value")
    if cab is not None and final_cost is not None and cab < final_cost:
        # any-time value below the verified best tour: the in-trace cost came from
        # a tour we cannot inspect -> not publishable without explanation
        reasons.append(f"trace cost {cab} < verified final {final_cost} (tour missing)")
    status = "ok"
    if final_cost is None:
        status = "no_solution"
    elif rc == -9 and cab is None:
        status = "killed"
    pre_t = None
    log_total = None
    if cab is None:
        status = "DNF"
    # is the DNF a budget exhaustion or preprocessing longer than the budget?
    if trace_kind == "lkh-stdout":
        for t, ln in H.read_timestamped(run_dir / "solver.log"):
            if "Preprocessing time" in ln and pre_t is None:
                pre_t = t
            if "Time.total" in ln:
                log_total = float(ln.split("=")[1].split()[0])
    if status == "DNF" and pre_t is not None and pre_t > budget:
        status = "DNF_preprocessing"
    publishable = (not status.startswith("DNF")) and (final_cost is not None) and verdict["ok"]
    opt = cell.get("published_opt")
    meta = {
        "solver": name, "kind": spec.get("kind"), "instance": cell["instance"],
        "n": inst["n"], "distance_type": inst["type"], "split": cell["split"],
        "budget": budget, "seed": cell["seed"], "grace": grace,
        "status": status, "publishable": publishable,
        "cost_at_budget": cab, "final_cost": final_cost,
        "verified": bool(verdict["ok"]), "verification": verdict,
        "tour_file": None if tour_src is None else str(tour_src.relative_to(run_dir)),
        "wall_s": wall, "returncode": rc,
        "trace_kind": trace_kind, "n_events": len(events),
        "time_to_first_tour_s": ttft,
        "trials_from_this_process": True,
        "preprocessing_wall_s": pre_t,
        "lkh_logged_total_s": log_total,
        "cpu_limit_mode": bool(spec.get("cpu_limit", True)),
        "budget_respected": wall <= budget + grace,
        "binary": str(_resolve(spec.get("binary", ""))) if spec.get("binary") else None,
        "binary_sha256": spec.get("_digest"),
        # recomputed after the run: a binary rebuilt while the run was in flight
        # (observed twice on 2026-12-02 for vendor/builds/r4-src) is flagged here
        "binary_sha256_at_end": (binary_digest(_resolve(spec["binary"]))
                                 if spec.get("binary") and _resolve(spec["binary"]).is_file()
                                 else None),
        "params": params, "cmd": " ".join(shlex.quote(c) for c in cmd),
        "instance_file": str(inst_path.relative_to(ROOT)),
        "instance_sha256": hashlib.sha256(inst_path.read_bytes()).hexdigest(),
        "loadavg_before": la0, "loadavg_after": la1,
        "host": platform.node(), "python": sys.version.split()[0],
        "utc": datetime.now(timezone.utc).isoformat(),
        "published_opt": opt,
        "ppm_vs_published": (None if (opt is None or final_cost is None)
                             else 1e6 * (final_cost - opt) / opt),
        "note": "; ".join(reasons),
    }
    (run_dir / "meta.json.tmp").write_text(json.dumps(meta, indent=2))
    (run_dir / "meta.json.tmp").replace(run_dir / "meta.json")  # atomic
    with open(run_dir / "anytime.csv", "w") as f:
        f.write("time_s,cost\n")
        for t, c in events:
            f.write(f"{t:.3f},{c}\n")
    meta["_run_dir"] = str(run_dir.relative_to(ROOT))
    # transient field for the table: "best completed run finished inside B"
    meta["final_tour_written_at_s"] = best_written_at
    meta["claimed_cost_event_at_s"] = claimed_at
    meta["claimed_cost_lag_vs_tour_write_s"] = lag
    meta["_final_tour_timed_in_budget"] = bool(
        claimed_at is not None and final_cost is not None and cab == final_cost
        and best_written_at <= budget + 1e-6) or bool(
        run_trace and final_cost is not None
        and any(c == final_cost and t <= budget + 1e-9 for t, c in run_events))
    return meta


# --------------------------------------------------------------------------
# statistics
# --------------------------------------------------------------------------

def _boot(xs: list[float], n_boot: int = 10000, seed: int = 0) -> list[float]:
    if not xs:
        return [float("nan"), float("nan")]
    import numpy as np
    rng = np.random.default_rng(seed)
    a = np.asarray(xs, float)
    m = a[rng.integers(0, len(a), size=(n_boot, len(a)))].mean(axis=1)
    return [float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))]


def _sign_test(w: int, l: int) -> tuple[float, float]:
    """two-sided exact sign test (ties dropped). Returns (p, min tractable n)."""
    n = w + l
    if n == 0:
        return 1.0, 0.0
    k = min(w, l)
    if n > 5000:  # normal approximation, continuity corrected
        mu, sd = n / 2, math.sqrt(n) / 2
        z = (k + 0.5 - mu) / sd
        p = math.erfc(abs(z) / math.sqrt(2))
    else:
        from math import comb
        p = min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2 ** n)
    return p, float("nan")


def paired(rows_a: list[dict], rows_b: list[dict], metric: str,
           require_evidence: bool = False) -> dict:
    """Paired statistics. ``require_evidence`` restricts cost metrics to rows whose
    tour existed at B (protocol v2); timing metrics (wall, ttft) are computed on
    every completed run and are labelled as such."""
    key = lambda r: (r["instance"], float(r["budget"]), int(r["seed"]))

    def keep(r):
        if r.get(metric) is None:
            return False
        if require_evidence and metric in ("cost_at_budget", "final_cost"):
            return bool(r.get("_final_tour_timed_in_budget"))
        return True
    A = {key(r): r for r in rows_a if keep(r)}
    B = {key(r): r for r in rows_b if keep(r)}
    common = sorted(set(A) & set(B))
    rels, diffs, cells = [], [], []
    w = l = t = 0
    for k in common:
        a, b = A[k][metric], B[k][metric]
        d = a - b
        r = d / b if b else 0.0
        rels.append(r)
        diffs.append(d)
        win = "A" if d < 0 else ("B" if d > 0 else "=")
        w += win == "A"
        l += win == "B"
        t += win == "="
        cells.append({"instance": k[0], "budget": k[1], "seed": k[2],
                      "A": a, "B": b, "diff": d, "rel": r, "win": win,
                      "A_ppm": A[k].get("ppm_vs_published"),
                      "B_ppm": B[k].get("ppm_vs_published")})
    p_sign, _ = _sign_test(w, l)
    return {"metric": metric, "n_pairs": len(common),
            "mean_rel": (sum(rels) / len(rels)) if rels else None,
            "median_rel": (sorted(rels)[len(rels) // 2]) if rels else None,
            "bootstrap_95ci_rel": _boot(rels),
            "A_better": w, "B_better": l, "ties": t, "sign_test_p": p_sign,
            "only_A": len(set(A) - set(B)), "only_B": len(set(B) - set(A)),
            "cells": cells}


# --------------------------------------------------------------------------
# driver
# --------------------------------------------------------------------------

def run(args, solvers: list[tuple[str, dict]], cells: list[dict], outdir: Path) -> int:
    outdir.mkdir(parents=True, exist_ok=True)
    for name, spec in solvers:
        b = spec.get("binary")
        if b:
            p = _resolve(b)
            if not p.exists():
                raise SystemExit(f"solver {name}: binary {p} missing")
            spec["_digest"] = binary_digest(p)
        elif spec.get("cmd_template"):
            exe = shlex.split(spec["cmd_template"].format(
                instance="x", budget="1", seed="1", tour_out="x", stats_out="x"))[0] \
                if "{" in spec["cmd_template"] else shlex.split(spec["cmd_template"])[0]
            p = Path(shutil.which(exe) or exe)
            spec["_digest"] = binary_digest(p) if p.is_file() else f"unresolved:{exe}"
    # run order: interleave A,B,A,B over cells; if a third solver is given,
    # rotate the order per cell so no solver systematically runs first.
    order: list[tuple[dict, str, dict]] = []
    for i, c in enumerate(cells):
        seq = solvers if len(solvers) <= 2 else \
            solvers[i % len(solvers):] + solvers[:i % len(solvers)]
        for name, spec in seq:
            order.append((c, name, spec))
    jsonl = outdir / "runs.jsonl"
    if jsonl.exists() and not args.append:
        jsonl.unlink()
    t_start = time.time()
    n_done = 0
    with open(jsonl, "a") as fh:
        for c, name, spec in order:
            if args.time_limit_s and time.time() - t_start > args.time_limit_s:
                print(f"[bench] wall-time limit {args.time_limit_s}s reached after "
                      f"{n_done} runs; stopping (partial results are on disk)")
                break
            rd = outdir / "runs" / name / c["instance"] / f"{c['budget']:g}s" / f"seed{c['seed']}"
            kind = spec.get("kind", "lkh")
            fn = (run_lkh_cell if kind == "lkh" else
                  run_eax_cell if kind == "eax" else run_external_cell)
            if fn is None:
                raise SystemExit(f"unknown solver kind {kind!r}")
            t0 = time.time()
            if spec.get("evaluator"):
                # EVALUATOR arms (kept for the record, never used as baseline):
                # a pre-existing solver's own run trees, re-filed into this
                # directory and re-analysed. Not run here.
                m = _import_existing(spec, c, rd)
            else:
                m = fn(name, spec, c, rd)
            if m is None:
                if spec.get("evaluator"):
                    print(f"[ -- ] {name:12s} {c['instance']:10s} {c['budget']:5g}s "
                          f"s{c['seed']}  not in this evaluator's run tree", flush=True)
                continue
            m["binary_sha256"] = spec.get("_digest")     # gate needs the digest too
            n_done += 1
            fh.write(json.dumps(m) + "\n")
            fh.flush()
            print(f"[{n_done:3d}] {name:12s} {c['instance']:10s} {c['budget']:5g}s "
                  f"s{c['seed']}  cab={m['cost_at_budget']} fin={m['final_cost']} "
                  f"ppm={'' if m['ppm_vs_published'] is None else round(m['ppm_vs_published'])} "
                  f"wall={m['wall_s']:.2f} st={m['status']} "
                  f"pub={m['publishable']} la={m['loadavg_before'][0]:.2f} "
                  f"({time.time() - t0:.1f}s)", flush=True)
    rows = load_rows(outdir)
    write_outputs(outdir, rows, [n for n, _ in solvers], cells)
    return 0


def _cell_table(rows_by_solver: dict[str, list[dict]], names: list[str],
                pairs: list[dict]) -> list[str]:
    """Markdown, one row per seed: `mean(ppm) -> no_tour` — the verified evidence.

    A run establishes cost c at budget B only if its tour existed by B
    (`_final_tour_timed_in_budget`). Runs with a value but no tour evidence are
    counted in `-> k` and never averaged into the mean."""
    import numpy as np
    L = []
    keys, seen = [], set()
    for p in pairs:
        k = (p["instance"], float(p["budget"]))
        if k not in seen:
            seen.add(k)
            keys.append(k)
    keys.sort()
    if all(r.get("_final_tour_timed_in_budget") is False for n in names
           for r in rows_by_solver.get(n, [])):
        return ["(no row carries tour-evidence information — re-run the cells; "
                "the table would be uninterpretable)"]
    n_of = {r["instance"]: r["n"] for n in names for r in rows_by_solver.get(n, [])}
    L.append("| instance | n | B | " + " | ".join(names) + " | status |")
    L.append("|" + "---|" * (len(names) + 4))
    for inst, b in keys:
        cells, st = [], []
        for n in names:
            sel = [r for r in rows_by_solver.get(n, [])
                   if r["instance"] == inst and float(r["budget"]) == b]
            if not sel:
                cells.append("—")
                st.append(f"{n}: not run")
                continue
            strong = [r for r in sel if r.get("_final_tour_timed_in_budget")
                      and r.get("cost_at_budget") is not None]
            ids = {id(r) for r in strong}
            weak = [r for r in sel if id(r) not in ids
                    and r.get("publishable") and r.get("cost_at_budget") is not None]
            dnf = [r for r in sel if r["status"].startswith("DNF")]
            nseed = len(sel)
            if not strong:
                if not any(r["status"].startswith("DNF") for r in sel):
                    cells.append("no-evidence")
                    st.append(f"{n}: {len(sel)} run(s), none with tour evidence at B")
                    continue
                kinds = {}
                for r in sel:
                    kinds[r["status"]] = kinds.get(r["status"], 0) + 1
                cells.append("DNF")
                st.append(f"{n}: " + ",".join(f"{k}×{v}" for k, v in kinds.items()))
                continue
            pp = [1e6 * (r["cost_at_budget"] - r["published_opt"]) / r["published_opt"]
                  for r in strong if r.get("published_opt")]
            mean = (f"{np.mean(pp):.0f}" if pp else
                    f"{np.mean([r['cost_at_budget'] for r in strong]):.0f}")
            rt = [min(pp), max(pp)] if pp else None
            txt = mean + (f" [{rt[0]:.0f}..{rt[1]:.0f}]" if rt and len(strong) > 1 else "")
            txt += f" ({len(strong)}/{nseed})"
            if weak:
                txt += f"→{len(weak)}"
            cells.append(txt)
            kk = {}
            for r in dnf:
                kk[r["status"]] = kk.get(r["status"], 0) + 1
            notes = [f"{v}×{k}" for k, v in kk.items()]
            if weak:
                notes.append(f"{len(weak)} no-tour-evidence")
            if notes:
                st.append(f"{n}: " + ", ".join(notes))
        L.append(f"| {inst} | {n_of.get(inst, '?')} | {b:g}s | " + " | ".join(cells)
                 + f" | {'; '.join(st)} |")
    return L


def _import_existing(spec: dict, cell: dict, run_dir: Path) -> dict | None:
    """Copy a foreign run dir (Meta.json layout of e.g. the EAX campaign) into the
    benchmark tree and re-run `analysis()` on it. Returns None when the foreign
    cell does not exist."""
    srcs = []
    for pat in spec.get("paths", []):
        srcs.append(Path(str(pat).format(instance=cell["instance"],
                                         budget=f"{cell['budget']:g}",
                                         budget_int=int(round(cell["budget"])),
                                         budget_s=f"{cell['budget']:g}",
                                         seed=cell["seed"])))
    src = next((p for p in srcs if p.is_dir() and any((p / f).exists() for f in
                ("Meta.json", "meta.json", "solver.log"))), None)
    if src is None:
        return None
    if run_dir.exists():
        shutil.rmtree(run_dir)
    shutil.copytree(src, run_dir)
    foreign = {}
    for nm in ("Meta.json", "meta.json"):
        f = run_dir / nm
        if f.exists():
            try:
                foreign = json.loads(f.read_text())
            except Exception:  # noqa: BLE001
                foreign = {}
            break
    if not (run_dir / "solver.log").exists():
        for cand in (spec.get("stdout", "stdout.log"), "stdout.log", "solver.log"):
            if (run_dir / cand).exists():
                shutil.copy(run_dir / cand, run_dir / "solver.log")
                break
    lp = run_dir / "solver.log"
    if lp.exists() and "\t" not in lp.read_text()[:200]:
        lp.write_text("\n".join(f"0.0\t{x}" for x in lp.read_text().splitlines()) + "\n")
    inst_p = Path(cell["path"])
    tp = next((run_dir / f for f in ("tour.tsp", "best.tour", "final.tour", "bestSolution.txt")
               if (run_dir / f).exists()), None)
    final_cost = None
    if tp is not None:
        try:
            tour = (V.read_tour(tp) if tp.suffix == ".tour" else
                    [int(x) for x in tp.read_text().split()[1:1 + V.parse_instance(inst_p)["n"]]])
            v = V.check(V.parse_instance(inst_p), tour)
            if v["ok"]:
                final_cost = v["length"]
                if tp.name != "tour.tsp":
                    shutil.copy(tp, run_dir / "tour.tsp")
        except Exception:  # noqa: BLE001
            final_cost = None
    if final_cost is None:
        for k in ("final_cost", "cost", "best_cost", "bestval"):
            if isinstance(foreign.get(k), (int, float)):
                final_cost = int(foreign[k])
                break
    if not (run_dir / "instance.tsp").exists():
        shutil.copy(inst_p, run_dir / "instance.tsp")
    meta = {
        "solver": spec.get("_name"), "kind": "imported", "imported_from": str(src),
        "instance": cell["instance"], "n": cell["n"], "split": cell["split"],
        "budget": cell["budget"], "seed": cell["seed"],
        "final_cost": final_cost, "tour_file": None,
        "returncode": 0, "wall_s": float(foreign.get("wall_s", 0.0) or 0.0),
        "trace_kind": spec.get("trace_kind", "eax-generations"),
        "trials_from_this_process": True,
        "preprocessing_wall_s": None,
        "loadavg_before": [float("nan")] * 3, "loadavg_after": [float("nan")] * 3,
        "params": foreign.get("params", {}), "foreign_meta": foreign,
        "binary": spec.get("binary"), "instance_file": str(inst_p),
        "published_opt": cell.get("published_opt"),
        "_run_dir": str(run_dir.relative_to(ROOT)),
    }
    a = analysis(meta)
    meta.update(a)
    meta["publishable"] = bool(a["evidence"] and a["cost_at_budget"] is not None)
    meta["_final_tour_timed_in_budget"] = bool(a["evidence"])
    meta["ppm_vs_published"] = (None if (cell.get("published_opt") is None or
                                         a["cost_at_budget"] is None)
                                else 1e6 * (a["cost_at_budget"] - cell["published_opt"])
                                / cell["published_opt"])
    (run_dir / "meta.json").write_text(json.dumps(meta, indent=1))
    return meta


def load_rows(outdir: Path) -> list[dict]:
    """Read runs.jsonl and RE-APPLY analysis() (so a table can be rebuilt, and so
    rows from an older driver version are re-scored under the current rule)."""
    rows = [json.loads(x) for x in (outdir / "runs.jsonl").read_text().splitlines() if x.strip()]
    for r in rows:
        if r.get("_run_dir") and (ROOT / r["_run_dir"]).is_dir():
            a = analysis(r)
            r.update(a)
            r["_final_tour_timed_in_budget"] = bool(a["evidence"])
            r["publishable"] = bool(a["evidence"] and a["cost_at_budget"] is not None)
    return rows


def write_outputs(outdir: Path, rows: list[dict], names: list[str],
                  cells: list[dict]) -> None:
    import numpy as np
    by = {n: [r for r in rows if r["solver"] == n] for n in names}
    pairs = []
    seen = set()
    keys: list[tuple] = []
    for c in cells:
        k = (c["instance"], float(c["budget"]))
        if k not in seen:
            seen.add(k)
            keys.append(k)
            pairs.append({"instance": c["instance"], "budget": float(c["budget"])})
    summary: dict = {"generated_utc": datetime.now(timezone.utc).isoformat(),
                     "solvers": {}, "comparisons": {}, "load": {}, "cell_wins": {}}
    for n in names:
        rs = by[n]
        pub = [r for r in rs if r["publishable"]]
        sp = [r for r in pub if r["split"] == "test"]
        tt = [r["time_to_first_tour_s"] for r in pub if r.get("time_to_first_tour_s")]
        summary["solvers"][n] = {
            "runs": len(rs), "publishable": len(pub), "dnf": len(rs) - len(pub),
            "test_split_rows": len(sp),
            "dnf_preprocessing": sum(1 for r in rs
                                     if r["status"] == "DNF_preprocessing"),
            "dnf_killed": sum(1 for r in rs if r["returncode"] == -9),
            "dnf_nosearch": sum(1 for r in rs if r["status"] == "DNF"
                                and r["returncode"] != -9),
            "ttft_median_s": float(np.median(tt)) if tt else None,
            "cpu_limit_mode": bool(rs and rs[0].get("cpu_limit_mode")),
            "digest": (rs[0]["binary_sha256"] if rs else None),
            "params": (rs[0]["params"] if rs else None),
            "means": {"wall_s": float(np.mean([r["wall_s"] for r in rs])) if rs else None},
        }
        summary["load"][n] = {
            "max_loadavg1_before": max((r["loadavg_before"][0] for r in rs), default=None),
            "mean_loadavg1_before": float(np.mean([r["loadavg_before"][0] for r in rs]))
            if rs else None}
    # pairwise comparisons: baseline names first (ref*), others after -> all pairs,
    # "vs best baseline" is read off the sign of the A_better count.
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            for metric in ("cost_at_budget", "final_cost", "wall_s",
                           "time_to_first_tour_s"):
                summary["comparisons"][f"{names[i]}_vs_{names[j]}:{metric}"] = \
                    paired(by[names[i]], by[names[j]], metric,
                           require_evidence=True)
    summary["evidence"] = {n: sum(1 for r in by[n]
                                   if r.get("_final_tour_timed_in_budget")) for n in names}
    # per-cell wins at (instance,budget) level (median over seeds -> winner per cell)
    if len(names) >= 2:
        A = {n: {} for n in names}
        for n in names:
            for r in by[n]:
                if r.get("_final_tour_timed_in_budget") and r.get("cost_at_budget") is not None:
                    A[n].setdefault((r["instance"], float(r["budget"])), []).append(
                        r["cost_at_budget"])
        cw = {n: 0 for n in names}
        ties = 0
        detail = []
        for k in sorted(set.intersection(*(set(A[n]) for n in names))):
            med = {n: float(np.median(A[n][k])) for n in names}
            best = min(med.values())
            winners = [n for n in names if med[n] == best]
            if len(winners) == 1:
                cw[winners[0]] += 1
            else:
                ties += 1
            detail.append({"instance": k[0], "budget": k[1], "median": med,
                           "winner": winners})
        summary["cell_wins"] = {"per_cell": cw, "ties": ties, "n_cells": len(detail),
                                "detail": detail}
    (outdir / "summary.json").write_text(json.dumps(summary, indent=1, default=str))

    L = []
    L.append(f"# R4-EV measurement table — {', '.join(names)}\n")
    L.append(f"Generated {summary['generated_utc']}. Every price below is "
             "`cost_at_budget` from timestamped trace events; DNF is a real cell "
             "(never dropped). Tour verification: `tsp/routes/r4_ev/verify.py` "
             "(independent parser + distances).\n")
    L.append("## Integrity line\n")
    for n in names:
        s_ = summary["solvers"][n]
        L.append(f"* `{n}`: runs={s_['runs']} publishable={s_['publishable']} "
                 f"dnf={s_['dnf']} (preprocessing {s_['dnf_preprocessing']}, "
                 f"killed {s_['dnf_killed']}, no-search-event {s_['dnf_nosearch']}) "
                 f"ttft_median={s_['ttft_median_s']} "
                 f"binary_sha256={s_['digest']} cpu_limit_mode={s_['cpu_limit_mode']} "
                 f"max_loadavg1={summary['load'][n]['max_loadavg1_before']}")
    if summary["cell_wins"]:
        cw = summary["cell_wins"]
        L.append(f"\nCell wins at (instance,budget) level (median over seeds): "
                 + ", ".join(f"{n}={cw['per_cell'][n]}" for n in names)
                 + f", ties={cw['ties']} of {cw['n_cells']} cells.")
    L.append("")
    for split in sorted({c["split"] for c in cells}):
        sub = [c for c in cells if c["split"] == split]
        L.append(f"## split `{split}`\n")
        L.append("`mean [min..max] (k/N)` = mean ppm vs the published optimum "
                 "(reporting only) over the k of N seed runs that have **tour "
                 "evidence at B**; `→m` = m further seed runs produced a value but "
                 "no tour evidence by B (excluded from the mean, never dropped from "
                 "the count). `DNF` = no cell value. Status column: DNF kinds "
                 "(preprocessing / killed / no-search-event) per arm.\n")
        L.extend(_cell_table(by, names, sub))
        L.append("")
    if len(names) >= 2:
        L.append("## Paired comparisons\n")
        L.append("A vs B on paired (instance,budget,seed) cells. A negative mean "
                 "relative difference means A has the LOWER value. Bootstrap 95 % CI "
                 "over paired cells (10 000 resamples); two-sided exact sign test.\n")
        L.append("| pair | metric | pairs | mean rel | median rel | 95% CI | A better | B better | ties | sign p |")
        L.append("|---|---|---|---|---|---|---|---|---|---|")
        for k, c in summary["comparisons"].items():
            if c["n_pairs"] == 0:
                continue
            ci = c["bootstrap_95ci_rel"]
            fmt = lambda x: "n/a" if x is None else f"{x:+.3e}"
            L.append(f"| {k.split(':')[0]} | {k.split(':')[1]} | {c['n_pairs']} | "
                     f"{fmt(c['mean_rel'])} | {fmt(c['median_rel'])} | "
                     f"[{ci[0]:+.2e}, {ci[1]:+.2e}] | {c['A_better']} | "
                     f"{c['B_better']} | {c['ties']} | {c['sign_test_p']:.3g} |")
        L.append("")
        for i in range(len(names)):
            for j in range(i + 1, len(names)):
                cc = summary["comparisons"].get(
                    f"{names[i]}_vs_{names[j]}:cost_at_budget")
                if not cc or not cc["cells"]:
                    continue
                L.append(f"### Per-cell wins/losses — {names[i]} (A) vs {names[j]} (B), "
                         "cost_at_budget / ppm\n")
                L.append("| instance | budget | seed | A | B | A ppm | B ppm | winner |")
                L.append("|---|---|---|---|---|---|---|---|")
                for c in cc["cells"]:
                    ap = "" if c["A_ppm"] is None else f"{c['A_ppm']:.0f}"
                    bp = "" if c["B_ppm"] is None else f"{c['B_ppm']:.0f}"
                    L.append(f"| {c['instance']} | {c['budget']:g}s | {c['seed']} | "
                             f"{c['A']} | {c['B']} | {ap} | {bp} | {c['win']} |")
                L.append("")
    L.append("## Protocol limitations\n")
    L.append("* Wall-clock budget; grace = max(2 s, 30 % B) for LKH/EAX, 20 % for "
             "external solvers. LKH TIME_LIMIT = B (measured from process start, so it "
             "includes preprocessing); on a loaded host the wall kill can precede the "
             "graceful exit and a run may be killed inside its first orbit.\n"
             "* The host is shared (load averages in the integrity line and in every "
             "`meta.json`); A/B comparisons are interleaved in rotation.\n"
             "* `time_to_first_tour_s` (trial file or first completed run) is the "
             "anytime axis for time-to-quality claims.\n"
             "* ppm vs the published optimum is computed offline after the run and is "
             "never an input to a solver. Entries marked `*` are not tour-verified.")
    (outdir / "table.md").write_text("\n".join(L) + "\n")

    # ---- machine-readable table for the eval README (per-cell medians) ----
    cell_median = {}
    for n in names:
        for r in by[n]:
            if r.get("_final_tour_timed_in_budget") and r.get("cost_at_budget") is not None:
                cell_median.setdefault((n, r["instance"], float(r["budget"])), []).append(
                    r["cost_at_budget"])
    deltas: dict = {}
    for (n, inst, b), vals in cell_median.items():
        deltas.setdefault(f"{inst}@{b:g}s", {})[n] = float(np.median(vals))
    base = next((n for n in names if n == "ref"), names[0] if names else None)
    for key, d in deltas.items():
        if base in d:
            bv = d[base]
            for n in names:
                if n in d:
                    d[f"{n}_minus_{base}"] = (d[n] - bv) / bv if bv else None
    (outdir / "table.json").write_text(json.dumps(
        {"base": base, "cells": deltas,
         "integrity": {n: summary["solvers"][n] for n in names},
         "cell_wins": summary.get("cell_wins", {})}, indent=1, default=str))


# --------------------------------------------------------------------------
# readiness gate
# --------------------------------------------------------------------------




def gate(solver_args: list[str], core: int | None, budget: float = 8.0,
         instance: str = "d1291") -> int:
    ok_all = True
    for arg in solver_args:
        name, spec = load_spec(arg)
        spec.setdefault("core", core)
        res = {"solver": name, "checks": {}}
        b = spec.get("binary")
        if b:
            p = _resolve(b)
            res["checks"]["binary_exists"] = p.is_file()
            res["checks"]["binary_executable"] = os.access(p, os.X_OK)
            res["checks"]["sha256"] = binary_digest(p) if p.is_file() else None
        ip = ROOT / "data" / "raw" / "tsplib" / "instances" / f"{instance}.tsp"
        if not ip.exists():
            ip = ROOT / "tsp" / "instances" / "generated" / f"{instance}.tsp"
        iinst = V.parse_instance(ip)
        cell = {"split": "gate", "instance": instance, "n": iinst["n"],
                "path": str(ip), "budget": budget, "seed": 1,
                "published_opt": None}
        rd = DATA / "gate" / (name + "_" + datetime.now().strftime("%H%M%S"))
        kind = spec.get("kind", "lkh")
        fn = {"lkh": run_lkh_cell, "eax": run_eax_cell, "external": run_external_cell}[kind]
        try:
            m = fn(name, spec, cell, rd)
        except Exception as e:  # noqa: BLE001
            m = {"publishable": False, "note": f"exception {e}"}
        res["checks"]["smoke_verified"] = bool(m.get("publishable"))
        res["checks"]["smoke_search_events"] = int(m.get("n_events") or 0) > 0
        res["checks"]["smoke_cost_at_budget"] = m.get("cost_at_budget")
        res["checks"]["smoke_final_cost"] = m.get("final_cost")
        res["checks"]["smoke_note"] = m.get("note")
        res["checks"]["smoke_score"] = m.get("score")
        res["checks"]["smoke_status"] = m.get("status")
        # a gate pass needs: binary present+executable, a verified tour, and at least
        # one timed search event (a pure-preprocessing pass proves nothing about search)
        res["ok"] = (res["checks"].get("binary_exists", True) is not False
                     and res["checks"].get("binary_executable", True) is not False
                     and res["checks"]["smoke_verified"]
                     and res["checks"]["smoke_search_events"])
        ok_all &= res["ok"]
        print(json.dumps(res, indent=1))
    return 0 if ok_all else 2


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------

def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--solver", action="append", required=True,
                   help="name=<spec.json|json>; first = A, second = B")
    r.add_argument("--split", default="dev", help="comma list: dev,val,test")
    r.add_argument("--instances", default=None, help="comma list (subset)")
    r.add_argument("--budgets", default=None, help="comma list (subset of primary)")
    r.add_argument("--seeds", default=None, help="comma list")
    r.add_argument("--core", type=int, default=20)
    r.add_argument("--out", required=True)
    r.add_argument("--append", action="store_true")
    r.add_argument("--time-limit-s", type=float, default=None,
                   help="safety stop (partial results stay on disk)")
    g = sub.add_parser("gate")
    g.add_argument("--solver", action="append", required=True)
    g.add_argument("--core", type=int, default=20)
    g.add_argument("--instance", default="d1291")
    g.add_argument("--budget", type=float, default=8.0)
    rep = sub.add_parser("report")
    rep.add_argument("--in-dir", required=True)
    a = ap.parse_args(argv)
    if a.cmd == "run":
        solvers = [load_spec(x) for x in a.solver]
        cells = split_cells(a.split.split(","),
                            [float(x) for x in a.budgets.split(",")] if a.budgets else None,
                            a.instances.split(",") if a.instances else None,
                            [int(x) for x in a.seeds.split(",")] if a.seeds else None)
        for _, spec in solvers:
            spec.setdefault("core", a.core)
        print(f"[bench] {len(cells)} cells x {len(solvers)} solver(s), core={a.core}, "
              f"load={load_avg()}", flush=True)
        return run(a, solvers, cells, Path(a.out) if Path(a.out).is_absolute()
                   else ROOT / a.out)
    if a.cmd == "gate":
        return gate(a.solver, a.core, a.budget, a.instance)
    if a.cmd == "report":
        d = Path(a.in_dir)
        rows = load_rows(d)
        names = []
        for r_ in rows:
            if r_["solver"] not in names:
                names.append(r_["solver"])
        ev_names = {r_["solver"] for r_ in rows if r_.get("kind") == "imported"}
        names.sort(key=lambda n: (0 if n.startswith("ref") else (2 if n in ev_names else 1), n))
        cells = [{"split": r_["split"], "instance": r_["instance"], "n": r_["n"],
                  "budget": r_["budget"]} for r_ in rows]
        order = {"dev": 0, "val": 1, "test": 2}
        cells.sort(key=lambda c: (order.get(c["split"], 9), c["instance"], c["budget"]))
        write_outputs(d, rows, names, cells)
        print(f"wrote {d/'table.md'} and {d/'summary.json'}")
        return 0
    return 64


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
