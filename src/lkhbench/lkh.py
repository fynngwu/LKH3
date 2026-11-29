"""Invoke LKH-3 on a parsed instance and decode its (cost, excess) objective.

Why this module exists
---------------------
LKH-3 is studied here as a black box that we must call *reproducibly*.  Three
facts about it drive the design (all verified against the reference build in
`vendor/lkh3-official`, see docs/research/lkh3-internals-and-prior-work.md):

1. For constrained problems LKH-3 prints ``Cost = <penalty>_<cost>``: see
   ``StatusReport.c``, ``printff("Cost = " GainFormat "_" GainFormat,
   CurrentPenalty, Cost)``.  So we build the composite
   ``G = penalty * K + cost`` with ``K`` large enough to hold any cost and
   decode it back with ``divmod``.  Comparing raw printed numbers across runs
   silently mixes distance and constraint violation.  LKH reports the cost in
   its internal fixed-point units (``Precision``, default 100), so trajectories
   are scaled by ``Precision`` to stay integral.

2. ``TOUR_FILE`` is only written while the incumbent is feasible
   (``WriteTour`` returns early if ``CurrentPenalty != 0``), so it cannot be
   used as the always-available solution channel.
   ``SINTEF_SOLUTION_FILE`` is written unconditionally at the end of every run.

3. A trial is the unit of search; ``RUNS`` restarts from the best tour.  The
   time budget is ``TIME_LIMIT`` (seconds, checked between trials) and the
   work budget is ``RUNS * MAX_TRIALS``; LKH has no notion of "target cost".

Everything a run needs is written into its own directory (parameters, log,
solution, environment) so a run can be re-executed from the directory alone.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import time
from dataclasses import dataclass, field
from pathlib import Path

from .instances import Instance, evaluate_routes

# Multiplier that packs (penalty, cost) into one comparable integer.  Costs for
# the benchmark instances are < 1e8, so 1e12 cannot collide.
PACK = 10**12

_GAIN = re.compile(r"^\s*([0-9]+)_([0-9]+)\s*$")


@dataclass(frozen=True)
class RunSpec:
    """Everything that determines a single LKH-3 invocation."""

    lkh_binary: Path
    time_limit_s: float
    runs: int = 1
    max_trials: int | None = None
    seed: int = 1
    extra_params: dict[str, str] = field(default_factory=dict)
    # LKH only checks TIME_LIMIT between trials, so a single trial can overshoot
    # the budget; we allow this grace period before killing the process.
    kill_grace_s: float = 120.0

    def parameter_lines(self, problem_file: str, sintef_file: str, tour_file: str = "lkh.tour") -> list[str]:
        """The exact .par content for this run.

        Every caller that builds a parameter file goes through here.  Gate 0
        found that a test assembled its own lines and silently dropped
        ``extra_params`` (VEHICLES), which reproduced the Phase 1 anomaly
        instead of testing the fix.  ``extra_params`` override the defaults.
        """
        # TOUR_FILE serves single-cycle problems (TSP); SINTEF_SOLUTION_FILE serves
        # multi-route ones (CVRP/VRPTW).  Both are set so either can be read.
        params = {
            "PROBLEM_FILE": problem_file,
            "SINTEF_SOLUTION_FILE": sintef_file,
            "TOUR_FILE": tour_file,
            "RUNS": str(self.runs),
            "SEED": str(self.seed),
            "TIME_LIMIT": f"{self.time_limit_s:g}",
            "TRACE_LEVEL": "1",
        }
        if self.max_trials is not None:
            params["MAX_TRIALS"] = str(self.max_trials)
        params.update(self.extra_params)  # explicit overrides win
        return [f"{k} = {v}" for k, v in params.items()]


@dataclass
class LkhResult:
    gain: int | None          # raw G = cost*PRECISION + penalty as printed
    cost: float | None        # decoded distance part
    penalty: int | None       # decoded constraint violation
    elapsed_s: float          # wall clock measured by us
    timed_out: bool
    returncode: int
    routes: list[list[int]]
    log_path: Path
    solution_path: Path


def pack(penalty: int, cost: int) -> int:
    """Pack LKH's (penalty, cost) into one lexicographically comparable integer."""
    return penalty * PACK + cost


def decode_gain(gain: int) -> tuple[int, int]:
    """Split a packed objective back into (distance cost, constraint penalty)."""
    penalty, cost = divmod(gain, PACK)
    return cost, penalty


def parse_result_line(log_text: str) -> tuple[int, int | None]:
    """Extract the best objective and the time LKH itself reports."""
    composite = plain = stats = None
    t = None
    for line in log_text.splitlines():
        # Unconstrained problems (TSP) report only through the statistics block.
        m = re.search(r"Cost\.min\s*=\s*([0-9]+)", line)
        if m:
            stats = int(m.group(1))
        # `Run 1: Cost = 55_28219, Time = ...` carries both parts explicitly;
        # a bare `  Cost = 32333` line is the same number without the split.
        m = re.search(r"Cost\s*=\s*([0-9]+)_([0-9]+)", line)
        if m:
            composite = pack(int(m.group(1)), int(m.group(2)))
            continue
        m = re.match(r"\s*Cost\s*=\s*([0-9]+)\s*$", line)
        if m:
            plain = int(m.group(1))
        m = re.match(r"\s*Time\.total\s*=\s*([0-9.]+)", line)
        if m:
            t = float(m.group(1))
    best = composite if composite is not None else (plain if plain is not None else stats)
    return best, t


def _to_gain(token: str) -> int:
    """`cost` -> (0, cost); `penalty_cost` -> (penalty, cost)."""
    if "_" in token:
        pen, cost = token.split("_")
        return pack(int(pen), int(cost))
    return pack(0, int(token))


def read_sintef_solution(path: Path, depot: int = 1) -> list[list[int]]:
    """Read SINTEF-format routes.

    ``SINTEF_WriteSolution.c`` also writes an instance header, a route count
    (``Number of routes : 27``) and a route total per line.  Only ``Route``
    lines are parsed, and the contract instrumentation appends ``# contract.``
    lines that are ignored -- Gate 0 found a harness that reported 0 routes on
    a feasible solution, so the parser is pinned by a test on a real file.
    """
    path = Path(path)
    routes: list[list[int]] = []
    if not path.exists():
        return routes
    # Node ids can be separated by tabs (the Homberger writer does): \s+ splits
    # on any whitespace, a literal space split silently drops such routes.
    for line in path.read_text(errors="replace").splitlines():
        m = re.match(r"\s*Route\s+\d+\s*:\s*(.*)$", line)
        if not m:
            continue
        tokens = [t for t in re.split(r"\s+", m.group(1).strip()) if t.isdigit()]
        if tokens:
            routes.append([int(v) for v in tokens])
    return routes


def read_tsplib_tour(path: Path) -> list[list[int]]:
    """Read a TSPLIB TOUR_SECTION tour (``-1`` terminated) as one cycle."""
    if not path.exists():
        return []
    nodes: list[int] = []
    in_section = False
    for line in path.read_text(errors="replace").splitlines():
        s = line.strip()
        if not in_section:
            if s.upper().startswith("TOUR_SECTION"):
                in_section = True
            continue
        if s.upper() in ("EOF", ""):
            continue
        for tok in s.split():
            if tok == "-1":
                return [nodes] if nodes else []
            nodes.append(int(tok))
    return [nodes] if nodes else []


def build_problem_file(inst: Instance, dest: Path) -> Path:
    """Write the instance in the original published format next to the run."""
    if inst.source_path is None:
        raise ValueError("instance has no source file")
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(inst.source_path, dest)
    return dest


def run_lkh(inst: Instance, spec: RunSpec, workdir: Path) -> LkhResult:
    """Execute one LKH-3 run inside ``workdir`` and return the decoded result."""
    workdir = Path(workdir)
    workdir.mkdir(parents=True, exist_ok=True)
    problem = build_problem_file(inst, workdir / inst.source_path.name)
    par = workdir / "lkh.par"
    sol = workdir / "lkh.solution"
    tour = workdir / "lkh.tour"
    log = workdir / "lkh.log"
    for stale in (sol, tour):
        if stale.exists():
            stale.unlink()
    par.write_text(
        "\n".join(spec.parameter_lines(problem.name, sol.name, tour.name)) + "\n"
    )

    t0 = time.monotonic()
    timed_out = False
    try:
        proc = subprocess.run(
            [str(spec.lkh_binary), par.name],
            cwd=workdir,
            capture_output=True,
            text=True,
            timeout=spec.time_limit_s + spec.kill_grace_s,
        )
        stdout, rc = proc.stdout, proc.returncode
    except subprocess.TimeoutExpired as exc:
        # LKH checks TIME_LIMIT between trials; a long trial can overshoot.
        # Kill and still harvest whatever the solution file holds.
        timed_out = True
        stdout = (exc.stdout or "") if isinstance(exc.stdout, str) else (exc.stdout or b"").decode("utf-8", "replace")
        rc = -9
    elapsed = time.monotonic() - t0
    log.write_text(stdout)

    gain, _ = parse_result_line(stdout)
    cost = pen = None
    if gain is not None:
        cost, pen = decode_gain(gain)
    if inst.problem_type == "TSP":
        routes = read_tsplib_tour(tour)
    else:
        routes = read_sintef_solution(sol, depot=inst.depots[0] if inst.depots else 1)
    return LkhResult(gain=gain, cost=cost, penalty=pen, elapsed_s=elapsed,
                     timed_out=timed_out, returncode=rc, routes=routes,
                     log_path=log, solution_path=sol)


def objective_of(inst: Instance, routes: list[list[int]]) -> tuple[float | None, str]:
    """Independent objective (distance) and feasibility verdict for ``routes``."""
    if not routes:
        return None, "no routes in solution file"
    cost, reason = evaluate_routes(inst, routes)
    return cost, reason
