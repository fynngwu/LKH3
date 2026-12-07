"""Unified, verified runner for the Round-8 strong-solver baselines.

Design rules (binding for this module)
--------------------------------------
* One cell = one fresh OS process on one (instance, solver, budget, seed).
* Wall-clock budget is enforced by the caller with a process-group kill.  The
  solver's own time limit is set to the same budget so that it can stop
  gracefully and write its incumbent.
* Every returned cost is recomputed by ``tsp.harness.check_tour`` from the raw
  TSPLIB coordinates; a solver's printed cost is stored separately and never
  used as the result.
* A tour is accepted at budget B only if its file was written no later than
  ``start + B + tolerance``.  Otherwise it is reported as ``over_budget`` and
  its cost is *not* used for the anytime table.
* No reference optimum, reference tour, or candidate file is passed to any
  solver.  Concorde is used only as an independent exact oracle.

The module deliberately has no dependency on the Round-7 route code.
"""
from __future__ import annotations

import json
import math
import os
import re
import shutil
import signal
import subprocess
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from tsp.harness import check_tour, parse_tsplib, read_tour  # noqa: E402

BIN = ROOT / "vendor" / "solvers" / "builds" / "bin"
LKH2 = BIN / "lkh2"
LKH3 = BIN / "lkh3"
EAX_ORIG = BIN / "ga-eax-original"
EAX_RESTART = BIN / "ga-eax-restart"
CONCORDE = BIN / "concorde"

SOLVERS = {
    "lkh2": LKH2,
    "lkh3": LKH3,
    "lkh3-gen": LKH3,
    "lkh3-multi": LKH3,
    "lkh3-full": LKH3,
    "eax-orig": EAX_ORIG,
    "eax-restart": EAX_RESTART,
    "eax-restart-85": EAX_RESTART,
    "concorde": CONCORDE,
}


@dataclass
class Cell:
    solver: str
    instance: str
    n: int
    budget: float
    seed: int
    cost: int | None = None
    verified_cost: int | None = None
    verified: bool = False
    wall: float | None = None
    status: str = "error"
    reported: int | None = None
    tour_path: str | None = None
    log_path: str | None = None
    extra: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "solver": self.solver, "instance": self.instance, "n": self.n,
            "budget": self.budget, "seed": self.seed, "cost": self.cost,
            "verified_cost": self.verified_cost, "verified": self.verified, "wall": self.wall, "status": self.status,
            "reported": self.reported, "tour_path": self.tour_path,
            "log_path": self.log_path, "extra": self.extra,
        }


def _extract_tour(path: Path, n: int, zero_based: bool = False) -> list[int]:
    """Extract an n-city permutation from LKH / EAX / Concorde tour files.

    Concorde's ``-o`` file is 0-based; ``zero_based=True`` shifts it to TSPLIB's
    1-based convention.  The caller verifies the result independently.
    """
    if not path.exists() or path.stat().st_size == 0:
        return []
    text = path.read_text(errors="replace")
    if "TOUR_SECTION" in text:
        tour = read_tour(path)
        if len(tour) == n and sorted(tour) == list(range(1, n + 1)):
            return tour
    nums: list[int] = []
    for line in text.splitlines():
        s = line.strip()
        if not s or s[0].isalpha():
            continue
        for tok in s.split():
            try:
                nums.append(int(tok))
            except ValueError:
                pass
    want = list(range(n)) if zero_based else list(range(1, n + 1))
    # Prefer the first "n followed by n ints" block (EAX / Concorde format).
    for i in range(len(nums) - n):
        if nums[i] == n:
            block = nums[i + 1:i + 1 + n]
            if sorted(block) == want:
                return [x + 1 for x in block] if zero_based else block
    # Otherwise scan for the last valid window.
    for i in range(len(nums) - n, -1, -1):
        block = nums[i:i + n]
        if sorted(block) == want:
            return [x + 1 for x in block] if zero_based else block
    return []


_EAX_HEADERS = ("NAME", "TYPE", "COMMENT", "DIMENSION", "CAPACITY",
                "EDGE_WEIGHT_TYPE", "EDGE_WEIGHT_FORMAT", "EDGE_DATA_FORMAT",
                "NODE_COORD_TYPE", "DISPLAY_DATA_TYPE")


def normalize_for_eax(src: Path, dst: Path) -> Path:
    """Rewrite ``KEY: VALUE`` headers as ``KEY : VALUE``.

    Nagata's evaluator reads a header with ``fscanf("%s")`` for the key and the
    next whitespace token as the value, so a missing space before the colon
    makes it read ``:`` as the EDGE_WEIGHT_TYPE and abort.  Several TSPLIB files
    (berlin52, ch130) are written without that space.  Only headers are touched;
    coordinates and section names are copied verbatim.
    """
    out: list[str] = []
    for raw in src.read_text().splitlines():
        line = raw.strip()
        key = line.split(":", 1)[0].strip().upper()
        if ":" in line and key in _EAX_HEADERS and not line.upper().startswith(("NODE_COORD_SECTION", "EOF")):
            k, v = line.split(":", 1)
            out.append(f"{k.strip()} : {v.strip()}")
        else:
            out.append(raw)
    dst.write_text("\n".join(out) + "\n")
    return dst


def _kill_group(proc: subprocess.Popen) -> None:
    try:
        os.killpg(proc.pid, signal.SIGKILL)
    except ProcessLookupError:
        pass


def _spawn(cmd: list[str], log_path: Path, timeout: float,
           core: int | None = None, cwd: Path | None = None) -> tuple[int, float]:
    """Run cmd in its own process group, pinned to ``core`` if given."""
    if core is not None and shutil.which("taskset"):
        cmd = ["taskset", "-c", str(core)] + cmd
    log_path.parent.mkdir(parents=True, exist_ok=True)
    t0 = time.monotonic()
    with open(log_path, "wb") as log:
        proc = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT,
                                stdin=subprocess.DEVNULL, start_new_session=True,
                                cwd=str(cwd) if cwd else None)
        try:
            proc.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            # Ask nicely first: GA-EAX-restart prints its incumbent on SIGTERM.
            try:
                os.killpg(proc.pid, signal.SIGTERM)
            except ProcessLookupError:
                pass
            try:
                proc.wait(timeout=2.0)
            except subprocess.TimeoutExpired:
                _kill_group(proc)
                try:
                    proc.wait(timeout=2.0)
                except subprocess.TimeoutExpired:
                    pass
        wall = time.monotonic() - t0
    return proc.returncode, wall


def _cell_dir(outdir: Path, solver: str, inst_name: str, budget: float,
              seed: int) -> Path:
    d = outdir / solver / inst_name / f"b{budget:g}_s{seed}"
    if d.exists():
        shutil.rmtree(d)
    d.mkdir(parents=True)
    return d


def _accept(cell: Cell, tour_path: Path, inst, start_wall: float,
            deadline: float, tolerance: float = 0.15) -> None:
    tour = _extract_tour(tour_path, inst.n, zero_based=(cell.solver == "concorde"))
    if not tour:
        cell.status = "no_tour"
        return
    ok, length, note = check_tour(inst, tour)
    if not ok:
        cell.status = f"invalid_tour:{note}"
        return
    mtime = tour_path.stat().st_mtime
    cell.verified = True
    cell.verified_cost = length
    cell.tour_path = str(tour_path)
    if mtime <= deadline + tolerance:
        cell.cost = length
        cell.status = "ok"
    else:
        cell.cost = None
        cell.status = "over_budget"
        cell.extra["tour_mtime_after_start"] = mtime - start_wall


def run_lkh(inst_path: Path, budget: float, seed: int, solver: str,
            outdir: Path, core: int | None = None,
            genetic: bool = False, runs: int | None = None,
            fraction: float = 0.85, timeout_extra: float = 0.5) -> Cell:
    inst = parse_tsplib(inst_path)
    d = _cell_dir(outdir, solver, inst.name, budget, seed)
    tour = d / "tour.tsp"
    par = d / "run.par"
    # LKH checks its clock inside FindTour and writes TOUR_FILE only after the
    # run returns.  Stopping a hair early lets it return and write, instead of
    # being killed with a good incumbent still only in memory.
    # GetTime() in LKH is CPU time (user+sys), while the campaign budget is
    # wall time.  On a shared host CPU/wall can be ~0.9, so stop at 85% of the
    # wall budget and let the process return, write its tour, and exit.
    search_budget = max(0.01, fraction * budget)
    params = {
        "PROBLEM_FILE": str(inst_path.resolve()),
        "TOUR_FILE": str(tour.resolve()),
        "RUNS": str(runs if runs is not None else (200 if genetic else 1)),
        "SEED": str(seed),
        "TIME_LIMIT": f"{search_budget:g}",
        "TOTAL_TIME_LIMIT": f"{search_budget:g}",
        "TRACE_LEVEL": "1",
    }
    if genetic:
        params.update({"POPULATION_SIZE": "10", "CROSSOVER": "EAX 30",
                       "RECOMBINATION": "EAX"})
    par.write_text("\n".join(f"{k} = {v}" for k, v in params.items()) + "\n")
    cmd = [str(SOLVERS[solver]), str(par)]
    t0 = time.time()
    rc, wall = _spawn(cmd, d / "solver.log", budget + timeout_extra, core=core)
    cell = Cell(solver=solver, instance=inst.name, n=inst.n, budget=budget,
                seed=seed, wall=wall, log_path=str(d / "solver.log"))
    log = (d / "solver.log").read_text(errors="replace")
    m = re.search(r"Cost\.min\s*=\s*(\d+)", log)
    if m:
        cell.reported = int(m.group(1))
    cell.extra.update({
        "returncode": rc,
        "crossover_events": log.count("Crossover("),
        "merge_events": log.count("Merged with"),
        "population_lines": log.count("Population:"),
        "params": params,
    })
    _accept(cell, tour, inst, t0, t0 + budget + timeout_extra - 0.35)
    if cell.status == "no_tour" and rc == -signal.SIGKILL:
        cell.status = "killed_no_tour"
    return cell


def run_eax_restart(inst_path: Path, budget: float, seed: int,
                    outdir: Path, core: int | None = None,
                    pop: int = 100, offspring: int = 30,
                    fraction: float = 1.0) -> Cell:
    inst = parse_tsplib(inst_path)
    d = _cell_dir(outdir, "eax-restart", inst.name, budget, seed)
    local = normalize_for_eax(inst_path, d / "instance.tsp")
    wall_budget = max(0.1, fraction * budget)
    tmax = max(1, int(math.ceil(wall_budget)))
    cmd = [str(EAX_RESTART), str(local.resolve()), str(pop), str(offspring),
           "-1", str(tmax), str(seed)]
    t0 = time.time()
    rc, wall = _spawn(cmd, d / "solver.log", wall_budget, core=core, cwd=d)
    log = (d / "solver.log").read_text(errors="replace")
    # The restart binary prints the best tour on termination.  Write it to a
    # file so the same verifier is used for every solver.
    nums: list[int] = []
    lines = log.splitlines()
    tour: list[int] = []
    for i, line in enumerate(lines):
        mm = re.match(rf"^{inst.n}\s+(\d+)\s*$", line.strip())
        if not mm:
            continue
        toks: list[str] = []
        for ln in lines[i + 1:]:
            s = ln.strip()
            if s in ("Successful", "Unsuccessful", "Total time:"):
                break
            if s.startswith("bestval"):
                break
            toks.extend(s.split())
        try:
            cand = [int(x) for x in toks[:inst.n]]
        except ValueError:
            continue
        if sorted(cand) == list(range(1, inst.n + 1)):
            tour = cand
    tour_path = d / "tour.tsp"
    if tour:
        from tsp.harness import write_tour
        ok, length, _ = check_tour(inst, tour)
        if ok:
            write_tour(tour_path, inst, tour, length)
    cell = Cell(solver="eax-restart", instance=inst.name, n=inst.n,
                budget=budget, seed=seed, wall=wall, log_path=str(d / "solver.log"))
    m = re.search(r"bestval\s*=\s*(\d+)", log)
    if m:
        cell.reported = int(m.group(1))
    cell.extra.update({"returncode": rc, "pop": pop, "offspring": offspring,
                       "tmax": tmax})
    _accept(cell, tour_path, inst, t0, t0 + wall_budget + 0.15)
    if cell.status == "no_tour" and rc == -signal.SIGKILL:
        cell.status = "killed_no_tour"
    return cell


def run_eax_original(inst_path: Path, budget: float, seed: int,
                     outdir: Path, core: int | None = None,
                     pop: int = 100, offspring: int = 30) -> Cell:
    """Original Nagata GA-EAX.  It has no time limit and a fixed RNG seed."""
    inst = parse_tsplib(inst_path)
    d = _cell_dir(outdir, "eax-orig", inst.name, budget, seed)
    local = normalize_for_eax(inst_path, d / "instance.tsp")
    prefix = "orig"
    cmd = [str(EAX_ORIG), "1", prefix, str(pop), str(offspring),
           str(local.resolve())]
    t0 = time.time()
    rc, wall = _spawn(cmd, d / "solver.log", budget, core=core, cwd=d)
    cell = Cell(solver="eax-orig", instance=inst.name, n=inst.n, budget=budget,
                seed=seed, wall=wall, log_path=str(d / "solver.log"))
    best = d / (prefix + "_BestSol")
    cell.extra.update({"returncode": rc, "pop": pop, "offspring": offspring,
                       "rng": "fixed seed 1111 upstream"})
    _accept(cell, best, inst, t0, t0 + budget + 0.15)
    if cell.status == "no_tour" and rc == -signal.SIGKILL:
        cell.status = "killed_no_tour"
    return cell


def run_concorde(inst_path: Path, budget: float, seed: int, outdir: Path,
                 core: int | None = None) -> Cell:
    inst = parse_tsplib(inst_path)
    d = _cell_dir(outdir, "concorde", inst.name, budget, seed)
    tour = d / "tour.tsp"
    cmd = [str(CONCORDE), "-s", str(seed), "-o", str(tour),
           str(inst_path.resolve())]
    t0 = time.time()
    rc, wall = _spawn(cmd, d / "solver.log", budget, core=core, cwd=d)
    cell = Cell(solver="concorde", instance=inst.name, n=inst.n, budget=budget,
                seed=seed, wall=wall, log_path=str(d / "solver.log"))
    log = (d / "solver.log").read_text(errors="replace")
    m = re.search(r"Optimal Solution:\s*([0-9.]+)", log)
    if m:
        cell.reported = int(round(float(m.group(1))))
    bb = re.search(r"Number of bbnodes:\s*(\d+)", log)
    cell.extra.update({"returncode": rc,
                       "bbnodes": int(bb.group(1)) if bb else None})
    _accept(cell, tour, inst, t0, t0 + budget + 0.15)
    return cell


RUNNERS = {
    "lkh2": lambda p, b, s, o, c: run_lkh(p, b, s, "lkh2", o, core=c),
    "lkh3": lambda p, b, s, o, c: run_lkh(p, b, s, "lkh3", o, core=c),
    "lkh3-gen": lambda p, b, s, o, c: run_lkh(p, b, s, "lkh3-gen", o, core=c,
                                              genetic=True),
    "lkh3-multi": lambda p, b, s, o, c: run_lkh(p, b, s, "lkh3-multi", o, core=c,
                                                runs=10000),
    "eax-orig": run_eax_original,
    "eax-restart": run_eax_restart,
    "eax-restart-85": lambda p, b, s, o, c: run_eax_restart(p, b, s, o, core=c,
                                                            fraction=0.85),
    "concorde": run_concorde,
}


def run_cell(solver: str, inst_path: Path, budget: float, seed: int,
             outdir: Path, core: int | None = None) -> Cell:
    return RUNNERS[solver](inst_path, budget, seed, outdir, core)


def append_jsonl(path: Path, cell: Cell) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a") as f:
        f.write(json.dumps(cell.to_dict(), sort_keys=True) + "\n")
