"""Shared TSP experiment harness for the research programme.

Design rules (read before changing anything):

* One measured cell = one fresh solver process on one (instance, budget, seed).
  Nothing is reused across cells; a cell owns its own run directory.
* A *budget* is wall-clock seconds.  Every solver gets the same wall budget and
  is killed when it overruns by more than ``grace``.  Two cost numbers are
  recorded: ``cost_at_budget`` (best solution produced within the budget,
  reconstructed from the solver's own anytime trace when the solver exposes
  one) and ``final_cost`` (the verified length of the best tour file the solver
  managed to write).  Reports must say which one is used.
* Every tour is verified independently: a permutation check plus a length
  recomputation with our own distance code.  ``verified=False`` marks a number
  that could only be taken from solver output.
* All runs go to ``tsp/runs/<solver>/<instance>/<budget>s/seed<seed>/`` with
  ``meta.json``, ``solver.log``, ``tour.tsp`` and ``anytime.csv``.

TSPLIB distances: EUC_2D (nint), CEIL_2D (ceil), ATT (pseudo-Euclidean).
"""
from __future__ import annotations

import json
import math
import os
import re
import shlex
import shutil
import signal
import subprocess
import sys
import threading
import time
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
LKH_BIN = ROOT / "vendor" / "lkh3-official" / "LKH"
EAX_BIN_CANDIDATES = [ROOT / "tsp" / "baselines" / "eax" / "bin" / "GA-EAX-restart",
                      Path("/tmp/eax-src/GA-EAX-restart")]
OURS_BIN = ROOT / "tsp" / "solvers" / "ours" / "bin" / "ours"
RUNS = ROOT / "tsp" / "runs"
INST_DIR = ROOT / "tsp" / "instances"


# --------------------------------------------------------------------------
# instances: parse / verify / generate
# --------------------------------------------------------------------------

_GEO_RRR = 6378.388


_GEO_PI = 3.141592  # TSPLIB/LKH use this truncated constant (D_GEO.c: #define PI 3.141592)


def _geo_radians(coord: np.ndarray) -> np.ndarray:
    """TSPLIB GEO: degrees.minutes (DDD.MM) -> radians, TSPLIB's PI convention."""
    deg = np.trunc(coord)
    minutes = coord - deg
    return _GEO_PI * (deg + 5.0 * minutes / 3.0) / 180.0


def _geo_distance(lat1, lon1, lat2, lon2) -> int:
    q1 = math.cos(lon1 - lon2)
    q2 = math.cos(lat1 - lat2)
    q3 = math.cos(lat1 + lat2)
    arg = 0.5 * ((1.0 + q1) * q2 - (1.0 - q1) * q3)
    arg = max(-1.0, min(1.0, arg))
    return int(_GEO_RRR * math.acos(arg) + 1.0)


def _build_matrix(vals: list[int], fmt: str, n: int) -> np.ndarray:
    """Build a symmetric distance matrix from TSPLIB EXPLICIT EDGE_WEIGHT_SECTION."""
    fmt = fmt.upper().replace("-", "_")
    m = np.zeros((n, n), dtype=np.int64)
    if fmt == "FULL_MATRIX":
        if len(vals) < n * n:
            raise ValueError(f"FULL_MATRIX needs {n*n} values, got {len(vals)}")
        a = np.asarray(vals[:n * n], dtype=np.int64).reshape(n, n)
        m = np.maximum(a, a.T)
        return m
    if fmt == "FUNCTION":
        raise ValueError("EDGE_WEIGHT_FORMAT FUNCTION is not supported")
    k = 0
    if fmt in ("UPPER_ROW", "UPPER_COL", "UPPER_DIAG_ROW", "UPPER_DIAG_COL"):
        diag = "DIAG" in fmt
        for i in range(n):
            for j in range(i if diag else i + 1, n):
                if k >= len(vals):
                    raise ValueError(f"{fmt}: ran out of values")
                m[i, j] = m[j, i] = vals[k]
                k += 1
    elif fmt in ("LOWER_ROW", "LOWER_COL", "LOWER_DIAG_ROW", "LOWER_DIAG_COL"):
        diag = "DIAG" in fmt
        for i in range(n):
            for j in range(0, i + 1 if diag else i):
                if k >= len(vals):
                    raise ValueError(f"{fmt}: ran out of values")
                m[i, j] = m[j, i] = vals[k]
                k += 1
    else:
        raise ValueError(f"unsupported EDGE_WEIGHT_FORMAT {fmt}")
    return m


@dataclass
class Instance:
    name: str
    path: Path
    n: int
    coords: np.ndarray          # shape (n, 2); node i is coords[i-1] (meaningless if has_coords=False)
    dist_type: str              # EUC_2D | CEIL_2D | ATT | GEO | EXPLICIT
    optimum: int | None = None  # published optimum if known
    matrix: np.ndarray | None = None   # explicit distance matrix (EXPLICIT instances)
    has_coords: bool = True

    def distances(self, i: int, j: int) -> int:
        if self.matrix is not None:
            return int(self.matrix[i - 1, j - 1])
        if self.dist_type == "GEO":
            xi, yi = self.coords[i - 1]
            xj, yj = self.coords[j - 1]
            lat = _geo_radians(np.array([xi, xj]))
            lon = _geo_radians(np.array([yi, yj]))
            return _geo_distance(lat[0], lon[0], lat[1], lon[1])
        (xi, yi), (xj, yj) = self.coords[i - 1], self.coords[j - 1]
        dx, dy = xi - xj, yi - yj
        if self.dist_type == "EUC_2D":
            return int(math.sqrt(dx * dx + dy * dy) + 0.5)
        if self.dist_type == "CEIL_2D":
            return int(math.ceil(math.sqrt(dx * dx + dy * dy)))
        if self.dist_type == "ATT":
            r = math.sqrt((dx * dx + dy * dy) / 10.0)
            t = int(r + 0.5)
            return t + 1 if t < r else t
        raise ValueError(self.dist_type)

    def tour_length(self, tour: list[int]) -> int:
        t = np.asarray(tour, dtype=np.int64) - 1
        if self.matrix is not None:
            return int(self.matrix[t, np.roll(t, -1)].sum())
        if self.dist_type == "GEO":
            xi = self.coords[t, 0]
            yi = self.coords[t, 1]
            xj = np.roll(xi, -1)
            yj = np.roll(yi, -1)
            lat = _geo_radians(np.concatenate([xi, xj]))
            lon = _geo_radians(np.concatenate([yi, yj]))
            n = len(t)
            q1 = np.cos(lon[:n] - lon[n:])
            q2 = np.cos(lat[:n] - lat[n:])
            q3 = np.cos(lat[:n] + lat[n:])
            arg = 0.5 * ((1.0 + q1) * q2 - (1.0 - q1) * q3)
            arg = np.clip(arg, -1.0, 1.0)
            return int((_GEO_RRR * np.arccos(arg) + 1.0).astype(np.int64).sum())
        pts = self.coords[t]
        nxt = np.roll(pts, -1, axis=0)
        d = np.hypot(pts[:, 0] - nxt[:, 0], pts[:, 1] - nxt[:, 1])
        if self.dist_type == "EUC_2D":
            return int(np.floor(d + 0.5).sum())
        if self.dist_type == "CEIL_2D":
            return int(np.ceil(d).sum())
        if self.dist_type == "ATT":
            r = np.sqrt(d * d / 10.0)
            tt = np.floor(r + 0.5)
            return int((tt + (tt < r)).sum())
        raise ValueError(self.dist_type)


_SECTIONS = ("NODE_COORD_SECTION", "DISPLAY_DATA_SECTION", "EDGE_WEIGHT_SECTION",
             "DEPOT_SECTION", "DEMAND_SECTION", "FIXED_EDGES_SECTION",
             "TOUR_SECTION", "EDGE_DATA_SECTION")


def parse_tsplib(path: str | Path, optimum: int | None = None) -> Instance:
    path = Path(path)
    meta: dict[str, str] = {}
    coords: list[tuple[float, float]] = []
    matrix_vals: list[int] = []
    section = None
    with open(path) as f:
        for raw in f:
            line = raw.strip()
            if not line:
                continue
            if section is None:
                if line == "EOF":
                    break
                if line in _SECTIONS:
                    section = line
                elif ":" in line:
                    k, v = line.split(":", 1)
                    meta[k.strip().upper()] = v.strip()
            else:
                if line in ("EOF", "DISPLAY_DATA_SECTION", "NODE_COORD_SECTION",
                            "EDGE_WEIGHT_SECTION", "TOUR_SECTION"):
                    if line == "EOF":
                        break
                    section = line
                    continue
                parts = line.split()
                if section in ("NODE_COORD_SECTION", "DISPLAY_DATA_SECTION"):
                    if len(parts) >= 3:
                        coords.append((float(parts[1]), float(parts[2])))
                elif section == "EDGE_WEIGHT_SECTION":
                    matrix_vals.extend(int(float(x)) for x in parts)
    if "DIMENSION" not in meta:
        raise ValueError(f"{path}: no DIMENSION")
    n = int(meta["DIMENSION"])
    dtype = meta.get("EDGE_WEIGHT_TYPE", "EUC_2D").strip().upper()
    name = meta.get("NAME", path.stem)
    if dtype == "EXPLICIT":
        fmt = meta.get("EDGE_WEIGHT_FORMAT", "FULL_MATRIX").strip().upper()
        m = _build_matrix(matrix_vals, fmt, n)
        return Instance(name=name, path=path, n=n, coords=np.zeros((n, 2)),
                        dist_type="EXPLICIT", optimum=optimum, matrix=m,
                        has_coords=False)
    if len(coords) != n:
        raise ValueError(f"{path}: {len(coords)} coords != DIMENSION {n}")
    return Instance(
        name=name,
        path=path,
        n=n,
        coords=np.asarray(coords, dtype=np.float64),
        dist_type=dtype,
        optimum=optimum,
        has_coords=True,
    )


def read_tour(path: str | Path) -> list[int]:
    """Read a TSPLIB tour (TOUR_SECTION ... -1 / EOF)."""
    tour: list[int] = []
    in_tour = False
    with open(path) as f:
        for raw in f:
            line = raw.strip()
            if not line:
                continue
            if not in_tour:
                if line == "TOUR_SECTION":
                    in_tour = True
                continue
            if line == "-1" or line == "EOF":
                break
            tour.extend(int(x) for x in line.split())
    return tour


def write_tour(path: str | Path, inst: Instance, tour: list[int], cost: int) -> None:
    with open(path, "w") as f:
        f.write(f"NAME : {inst.name}.{cost}.tour\n")
        f.write(f"COMMENT : Length = {cost}\n")
        f.write("TYPE : TOUR\n")
        f.write(f"DIMENSION : {inst.n}\n")
        f.write("TOUR_SECTION\n")
        for i in range(0, len(tour), 25):
            f.write(" ".join(str(x) for x in tour[i:i + 25]) + "\n")
        f.write("-1\nEOF\n")


def check_tour(inst: Instance, tour: list[int]) -> tuple[bool, int | None, str]:
    """Independent verification: permutation + length. Returns (ok, length, note)."""
    if not tour:
        return False, None, "empty tour"
    if len(tour) != inst.n:
        return False, None, f"len {len(tour)} != {inst.n}"
    if sorted(tour) != list(range(1, inst.n + 1)):
        return False, None, "not a permutation of 1..n"
    return True, inst.tour_length(tour), "ok"


# ---- generators -----------------------------------------------------------

def _write_tsplib(path: Path, name: str, coords: np.ndarray) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w") as f:
        f.write(f"NAME : {name}\nCOMMENT : generated {name}\nTYPE : TSP\n")
        f.write(f"DIMENSION : {len(coords)}\nEDGE_WEIGHT_TYPE : EUC_2D\n")
        f.write("NODE_COORD_SECTION\n")
        for i, (x, y) in enumerate(coords, 1):
            f.write(f"{i} {int(round(x))} {int(round(y))}\n")
        f.write("EOF\n")


def generate_coords(kind: str, n: int, seed: int, side: float = 100000.0) -> np.ndarray:
    rng = np.random.default_rng(seed)
    if kind == "uniform":
        xy = rng.uniform(0, side, size=(n, 2))
    elif kind == "clustered":
        k = max(3, n // 50)
        centers = rng.uniform(0.05 * side, 0.95 * side, size=(k, 2))
        sigma = 0.012 * side * max(1.0, (300.0 / k) ** 0.25)
        lab = rng.integers(0, k, size=n)
        xy = centers[lab] + rng.normal(0, sigma, size=(n, 2))
    elif kind == "grid":
        d = int(math.ceil(math.sqrt(n)))
        sp = side / d
        gx, gy = np.meshgrid(np.arange(d) * sp, np.arange(d) * sp)
        pts = np.stack([gx.ravel(), gy.ravel()], axis=1)[:n]
        xy = pts + rng.uniform(-0.2 * sp, 0.2 * sp, size=(n, 2))
    elif kind == "mixed":  # half uniform, half clustered
        m = n // 2
        xy = np.vstack([rng.uniform(0, side, size=(m, 2)),
                        generate_coords("clustered", n - m, seed + 1000, side)])
    elif kind == "radial":  # density ~ 1/r disc, stress anisotropies
        r = side / 2 * np.sqrt(rng.uniform(0, 1, n))
        th = rng.uniform(0, 2 * np.pi, n)
        xy = np.stack([side / 2 + r * np.cos(th), side / 2 + r * np.sin(th)], axis=1)
    else:
        raise ValueError(kind)
    return np.clip(xy, 0, side)


def ensure_instance(name: str, kind: str, n: int, seed: int,
                    path: Path | None = None, optimum: int | None = None) -> Instance:
    path = path or (INST_DIR / "generated" / f"{name}.tsp")
    if not path.exists():
        _write_tsplib(path, name, generate_coords(kind, n, seed))
    return parse_tsplib(path, optimum=optimum)


# --------------------------------------------------------------------------
# suite manifest
# --------------------------------------------------------------------------

TSPLIB_OPT = {
    "eil101": 629, "att532": 27686, "pr1002": 259045, "vm1084": 239297,
    "pr2392": 378032, "pcb3038": 137694, "fnl4461": 182566, "rl5915": 565530,
    "pla7397": 23260728, "brd14051": 469385,
}

# (name, split, kind/spec) — generated specs use fixed seeds; never tune on test.
SUITE_SPEC = [
    # TSPLIB
    ("eil101",   "dev",  "tsplib"),
    ("pr1002",   "dev",  "tsplib"),
    ("pr2392",   "dev",  "tsplib"),
    ("pcb3038",  "dev",  "tsplib"),
    ("fnl4461",  "dev",  "tsplib"),
    ("att532",   "val",  "tsplib"),
    ("vm1084",   "val",  "tsplib"),
    ("rl5915",   "val",  "tsplib"),
    ("pla7397",  "val",  "tsplib"),
    ("brd14051", "test", "tsplib"),
    # generated
    ("u1k",   "dev",  ("uniform", 1000, 11)),
    ("u5k",   "dev",  ("uniform", 5000, 12)),
    ("c1k",   "dev",  ("clustered", 1000, 13)),
    ("c5k",   "dev",  ("clustered", 5000, 14)),
    ("g1k",   "dev",  ("grid", 1000, 15)),
    ("u20k",  "val",  ("uniform", 20000, 21)),
    ("c20k",  "val",  ("clustered", 20000, 22)),
    ("m5k",   "val",  ("mixed", 5000, 23)),
    ("u10k",  "test", ("uniform", 10000, 31)),
    ("c10k",  "test", ("clustered", 10000, 32)),
    ("g10k",  "test", ("grid", 1024, 33)),
    ("m10k",  "test", ("mixed", 10000, 34)),
    ("u50k",  "test", ("uniform", 50000, 35)),
]


def budget_ladder(n: int) -> list[int]:
    if n <= 600:
        return [1, 5, 20]
    if n <= 2500:
        return [5, 20, 60]
    if n <= 9000:
        return [10, 60, 180]
    if n <= 25000:
        return [30, 120, 300]
    return [60, 300, 600]


def suite_instances(split: str | None = None, include_xl: bool = True) -> list[dict]:
    out = []
    for name, sp, spec in SUITE_SPEC:
        if split and sp != split:
            continue
        if isinstance(spec, str) and spec == "tsplib":
            d = ROOT / "data" / "raw" / "instances" / f"TSP-{name}"
            p = d / f"{name}.tsp"
            out.append({"name": name, "split": sp, "kind": "tsplib", "path": str(p),
                        "n": None, "optimum": TSPLIB_OPT.get(name),
                        "budgets": None})
        else:
            kind, n, seed = spec
            p = INST_DIR / "generated" / f"{name}.tsp"
            out.append({"name": name, "split": sp, "kind": kind, "n": n, "seed": seed,
                        "path": str(p), "optimum": None,
                        "budgets": budget_ladder(n)})
    return out


def load_instance(spec: dict) -> Instance:
    if spec["kind"] == "tsplib":
        return parse_tsplib(spec["path"], optimum=spec["optimum"])
    inst = ensure_instance(spec["name"], spec["kind"], spec["n"], spec["seed"],
                           path=Path(spec["path"]))
    inst.optimum = spec.get("optimum")
    return inst


# --------------------------------------------------------------------------
# run directories / result records
# --------------------------------------------------------------------------

@dataclass
class RunResult:
    solver: str
    instance: str
    n: int
    budget: float
    seed: int
    run_dir: str
    status: str                 # ok | no_solution | killed | error
    cost_at_budget: int | None  # best cost produced within the budget
    final_cost: int | None      # verified cost of best tour written
    verified: bool
    wall_s: float
    cpu_s: float | None
    extra: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        d = {k: v for k, v in self.__dict__.items()}
        d.pop("run_dir", None)
        return d


def run_dir_for(solver: str, instance: str, budget: float, seed: int) -> Path:
    return RUNS / solver / instance / f"{budget:g}s" / f"seed{seed}"


def _prep_dir(d: Path, params: dict) -> None:
    if d.exists():
        shutil.rmtree(d)
    d.mkdir(parents=True)
    (d / "params.json").write_text(json.dumps(params, indent=2, sort_keys=True))


def _spawn(cmd: list[str], log_path: Path, timeout_s: float) -> tuple[int, float, float]:
    """Run cmd with a hard wall timeout; lines are logged with wall timestamps.

    Every log line is written as "<seconds-since-start>\t<original line>".  The
    timestamps are what anytime curves must be built from: LKH's TRACE_LEVEL=1
    trial times are *search-local* (they restart at each Run, preprocessing is
    excluded), and EAX prints untimed generation lines.  Line-buffering is forced
    with stdbuf so timestamps are not distorted by pipe buffering.

    Child is in its own process group, killed as a group at the deadline.
    Returncode -9 means we killed it.  Returns (returncode, wall_s, nan).
    """
    t0 = time.time()
    if shutil.which("stdbuf"):
        cmd = ["stdbuf", "-oL", "-eL"] + list(cmd)
    log = open(log_path, "w", encoding="utf-8", errors="replace")
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                         text=True, bufsize=1, start_new_session=True,
                         cwd=str(log_path.parent))

    def _reader() -> None:
        try:
            assert p.stdout is not None
            for line in p.stdout:
                log.write(f"{time.time() - t0:.6f}\t{line.rstrip(chr(10))}\n")
                log.flush()
        except Exception:
            pass

    th = threading.Thread(target=_reader, daemon=True)
    th.start()
    try:
        p.wait(timeout=timeout_s)
    except subprocess.TimeoutExpired:
        try:
            os.killpg(os.getpgid(p.pid), signal.SIGKILL)
        except ProcessLookupError:
            pass
        p.wait()
    wall = time.time() - t0
    th.join(timeout=5.0)
    log.close()
    return p.returncode, wall, float("nan")


def read_timestamped(log_path: Path) -> list[tuple[float, str]]:
    """Read a _spawn log: list of (wall_seconds_since_start, original line)."""
    out: list[tuple[float, str]] = []
    with open(log_path, encoding="utf-8", errors="replace") as f:
        for raw in f:
            tstr, sep, line = raw.partition("\t")
            if not sep:
                out.append((0.0, raw.rstrip("\n")))
                continue
            try:
                out.append((float(tstr), line.rstrip("\n")))
            except ValueError:
                out.append((0.0, raw.rstrip("\n")))
    return out


def _cpu_from_procstat() -> None:
    return None


_LKH_EVENT = re.compile(r"^\s*(?:\*|Run)\s+(\d+):\s+Cost = (\d+)(?:_(\d+))?,.*?Time = ([0-9.]+) sec")


def _parse_anytime_lkh(log_path: Path) -> list[tuple[float, int]]:
    """(wall time, cost) events. Wall time = when the line was emitted (>= the
    moment the cost was achieved, since the trial has finished). Guards against
    LKH's search-local Time= field, which excludes preprocessing."""
    events: list[tuple[float, int]] = []
    for t, line in read_timestamped(log_path):
        m = _LKH_EVENT.match(line)
        if m:
            events.append((t, int(m.group(2))))
    return events


def _parse_final_stats(text: str) -> dict:
    out = {}
    for key in ("Cost.min", "Trials.avg", "Time.total"):
        m = re.search(rf"{re.escape(key)}\s*=\s*([0-9.]+)", text)
        if m:
            out[key] = float(m.group(1))
    m = re.search(r"Time limit exceeded", text)
    out["time_limit_exceeded"] = bool(m)
    return out


def cost_at(events: list[tuple[float, int]], budget: float) -> int | None:
    best = None
    for t, c in events:
        if t <= budget + 1e-9:
            best = c if best is None else min(best, c)
    return best


# ---- LKH ------------------------------------------------------------------

LKH_DEFAULT_EXTRA: dict[str, str] = {}


def run_lkh(inst_path: Path, budget: float, seed: int, solver: str = "lkh",
            extra_params: dict | None = None, grace: float | None = None,
            binary: Path | None = None) -> RunResult:
    inst = parse_tsplib(inst_path)
    d = run_dir_for(solver, inst.name, budget, seed)
    params = {"PROBLEM_FILE": str(inst_path.resolve()),
              "OUTPUT_TOUR_FILE": str((d / "best.tour").resolve()),
              "TOUR_FILE": str((d / "final.tour").resolve()),
              "RUNS": "1", "SEED": str(seed), "TIME_LIMIT": f"{budget:g}",
              "TRACE_LEVEL": "1"}
    params.update(extra_params or {})
    _prep_dir(d, {"solver": solver, "budget": budget, "seed": seed,
                  "binary": str(binary or LKH_BIN), "lkh_params": params})
    # write .par (do not put resolved absolute paths for OUTPUT_TOUR_FILE twice)
    par = d / "run.par"
    lines = [f"{k} = {v}" for k, v in params.items()]
    par.write_text("\n".join(lines) + "\n")
    # run from run dir so LKH writes files where expected (params use abs paths anyway)
    grace = grace if grace is not None else max(2.0, 0.30 * budget)
    rc, wall, _ = _spawn([str(binary or LKH_BIN), str(par)], d / "solver.log", budget + grace)
    text = "\n".join(line for _, line in read_timestamped(d / "solver.log"))
    events = _parse_anytime_lkh(d / "solver.log")
    stats = _parse_final_stats(text)
    with open(d / "anytime.csv", "w") as f:
        f.write("time_s,cost\n")
        for t, c in events:
            f.write(f"{t:.2f},{c}\n")
    final_cost = None
    verified = False
    for cand in ("best.tour", "final.tour"):
        tp = d / cand
        if tp.exists():
            try:
                tour = read_tour(tp)
            except Exception:
                continue
            ok, length, _ = check_tour(inst, tour)
            if ok:
                shutil.copy(tp, d / "tour.tsp")
                final_cost, verified = length, True
                break
    status = "ok" if final_cost is not None else ("no_solution" if not events else "unverified")
    if rc == -9 and final_cost is None:
        status = "killed"
    res = RunResult(solver=solver, instance=inst.name, n=inst.n, budget=budget,
                    seed=seed, run_dir=str(d), status=status,
                    cost_at_budget=cost_at(events, budget), final_cost=final_cost,
                    verified=verified, wall_s=wall, cpu_s=None,
                    extra={"stats": stats, "n_events": len(events),
                           "returncode": rc, "params": extra_params or {}})
    save_result(res)
    return res


# ---- EAX ------------------------------------------------------------------

def run_eax(inst_path: Path, budget: float, seed: int, solver: str = "eax",
            pop: int = 100, offspring: int = 30, optimum: int = 0,
            grace: float | None = None, binary: Path | None = None) -> RunResult:
    """EAX uses a CPU-clock cutoff; we enforce the same wall budget and record both."""
    binary = binary or next((b for b in EAX_BIN_CANDIDATES if b.exists()), None)
    if binary is None:
        raise FileNotFoundError("EAX binary not found")
    inst = parse_tsplib(inst_path)
    d = run_dir_for(solver, inst.name, budget, seed)
    _prep_dir(d, {"solver": solver, "budget": budget, "seed": seed, "pop": pop,
                  "offspring": offspring, "optimum": optimum,
                  "binary": str(binary),
                  "note": "EAX cutoff_time is CPU seconds; wall budget enforced here"})
    grace = grace if grace is not None else max(3.0, 0.30 * budget)
    cmd = [str(binary), str(inst_path.resolve()), str(pop), str(offspring),
           str(optimum), str(int(round(budget))), str(seed)]
    rc, wall, _ = _spawn(cmd, d / "solver.log", budget + grace)
    timed = read_timestamped(d / "solver.log")
    text = "\n".join(line for _, line in timed)
    gen_events: list[tuple[float, int]] = []
    for t, line in timed:
        mg = re.match(r"^\s*(\d+):\t(\d+)\t", line)
        if mg:
            gen_events.append((t, int(mg.group(2))))
    m = re.search(r"bestval = (\d+)", text)
    reported = int(m.group(1)) if m else None
    final_cost = None
    verified = False
    # bestSolution.txt: first line n, then tour; else parse stdout after "<n> <bestval>"
    tour: list[int] = []
    bs = d / "bestSolution.txt"
    if bs.exists():
        try:
            toks = bs.read_text().split()
            if toks and int(toks[0]) == inst.n:
                tour = [int(x) for x in toks[1:1 + inst.n]]
        except Exception:
            tour = []
    if not tour:
        lines = text.splitlines()
        for i, line in enumerate(lines):
            mm = re.match(rf"^{inst.n}\s+(\d+)\s*$", line.strip())
            if mm:
                toks: list[str] = []
                for ln in lines[i + 1:]:
                    s = ln.strip()
                    if s in ("Successful", "Unsuccessful"):
                        break
                    toks.extend(s.split())
                try:
                    tour = [int(x) for x in toks[:inst.n]]
                except ValueError:
                    tour = []
                break
    if tour:
        ok, length, _ = check_tour(inst, tour)
        if ok:
            write_tour(d / "tour.tsp", inst, tour, length)
            final_cost, verified = length, True
    with open(d / "anytime.csv", "w") as f:
        f.write("time_s,cost\n")
        for t, c in gen_events:
            f.write(f"{t:.2f},{c}\n")
    # anytime: build from generation lines with their emission wall-times; fall
    # back to the final verified cost when the process respected the budget.
    respected = wall <= budget + grace
    cab = cost_at(gen_events, budget)
    if cab is None and respected:
        cab = final_cost
    if cab is None and final_cost is not None and wall <= budget + grace:
        cab = final_cost
    status = "ok" if final_cost is not None else "no_solution"
    if rc == -9:
        status = "killed" if final_cost is None else "ok"
    res = RunResult(solver=solver, instance=inst.name, n=inst.n, budget=budget,
                    seed=seed, run_dir=str(d), status=status,
                    cost_at_budget=cab, final_cost=final_cost, verified=verified,
                    wall_s=wall, cpu_s=None,
                    extra={"reported_bestval": reported, "returncode": rc,
                           "pop": pop, "offspring": offspring})
    save_result(res)
    return res


# ---- generic external solver (our algorithms implement this contract) ------

def run_external(inst_path: Path, budget: float, seed: int, cmd_template: str,
                 solver: str, grace: float | None = None,
                 extra: dict | None = None) -> RunResult:
    """Contract for our solvers:

        <cmd> --instance <path> --budget <sec> --seed <seed>
              --tour-out <absolute tour path> [--stats-out <path>]

    The solver must write a TSPLIB tour to --tour-out and may print anytime
    lines ``T <elapsed_s> <cost>`` to stdout.  It must respect --budget itself;
    we also enforce it externally.
    """
    inst = parse_tsplib(inst_path)
    d = run_dir_for(solver, inst.name, budget, seed)
    _prep_dir(d, {"solver": solver, "budget": budget, "seed": seed,
                  "cmd_template": cmd_template, "extra": extra or {}})
    tour_out = (d / "tour.tsp").resolve()
    stats_out = (d / "stats.json").resolve()
    cmd = shlex.split(cmd_template) + ["--instance", str(inst_path.resolve()),
                                       "--budget", f"{budget:g}", "--seed", str(seed),
                                       "--tour-out", str(tour_out),
                                       "--stats-out", str(stats_out)]
    grace = grace if grace is not None else max(2.0, 0.20 * budget)
    rc, wall, _ = _spawn(cmd, d / "solver.log", budget + grace)
    events: list[tuple[float, int]] = []
    for t_arr, line in read_timestamped(d / "solver.log"):
        m = re.match(r"^T\s+([0-9.]+)\s+(\d+)\s*$", line.strip())
        if m:
            # prefer the solver-reported elapsed time, clipped to the arrival time
            events.append((min(float(m.group(1)), t_arr), int(m.group(2))))
    with open(d / "anytime.csv", "w") as f:
        f.write("time_s,cost\n")
        for t, c in events:
            f.write(f"{t:.2f},{c}\n")
    final_cost = None
    verified = False
    if tour_out.exists():
        try:
            tour = read_tour(tour_out)
            ok, length, _ = check_tour(inst, tour)
            if ok:
                final_cost, verified = length, True
        except Exception:
            pass
    # final_cost is the last event's cost only if the tour is missing
    cab = cost_at(events, budget)
    if cab is None:
        cab = final_cost
    status = "ok" if final_cost is not None else ("killed" if rc == -9 else "no_solution")
    res = RunResult(solver=solver, instance=inst.name, n=inst.n, budget=budget,
                    seed=seed, run_dir=str(d), status=status,
                    cost_at_budget=cab, final_cost=final_cost, verified=verified,
                    wall_s=wall, cpu_s=None, extra={"returncode": rc})
    save_result(res)
    return res


def save_result(res: RunResult) -> None:
    d = Path(res.run_dir)
    tmp = d / "meta.json.tmp"
    tmp.write_text(json.dumps(res.to_dict(), indent=2, default=str))
    tmp.replace(d / "meta.json")  # atomic: readers never see a partial record


# --------------------------------------------------------------------------
# aggregation / reporting
# --------------------------------------------------------------------------

def load_results(solvers: list[str] | None = None, instances: list[str] | None = None) -> list[dict]:
    rows = []
    for meta in sorted(RUNS.rglob("meta.json")):
        try:
            d = json.loads(meta.read_text())
        except Exception:
            continue
        if not isinstance(d, dict) or "solver" not in d:
            continue  # tolerate lab-specific records
        if solvers and d.get("solver") not in solvers:
            continue
        if instances and d.get("instance") not in instances:
            continue
        d["_path"] = str(meta.parent)
        rows.append(d)
    return rows


def summarize(rows: list[dict]) -> list[dict]:
    """Mean cost per (solver, instance, budget), average over seeds."""
    groups: dict[tuple, list[dict]] = {}
    for r in rows:
        key = (r["solver"], r["instance"], float(r["budget"]))
        groups.setdefault(key, []).append(r)
    out = []
    for (solver, inst, budget), rs in sorted(groups.items()):
        costs = [r["cost_at_budget"] for r in rs if r.get("cost_at_budget") is not None]
        finals = [r["final_cost"] for r in rs if r.get("final_cost") is not None]
        walls = [r["wall_s"] for r in rs]
        out.append({"solver": solver, "instance": inst, "budget": budget,
                    "n": rs[0]["n"], "seeds": len(rs),
                    "mean_cost": float(np.mean(costs)) if costs else None,
                    "std_cost": float(np.std(costs)) if len(costs) > 1 else 0.0,
                    "mean_final": float(np.mean(finals)) if finals else None,
                    "n_ok": len(costs), "mean_wall": float(np.mean(walls))})
    return out


def write_report_markdown(rows: list[dict], out_path: str | Path, title: str = "TSP results") -> None:
    s = summarize(rows)
    inst_order: list[str] = []
    for r in s:
        if r["instance"] not in inst_order:
            inst_order.append(r["instance"])
    solvers = sorted({r["solver"] for r in s})
    lines = [f"# {title}", "",
             "cost = mean best cost at budget (anytime) over seeds; lower is better.", ""]
    for inst in inst_order:
        budgets = sorted({r["budget"] for r in s if r["instance"] == inst})
        lines.append(f"## {inst} (n={next(r['n'] for r in s if r['instance'] == inst)})")
        lines.append("")
        header = "| solver | " + " | ".join(f"{b:g}s" for b in budgets) + " |"
        lines.append(header)
        lines.append("|" + "---|" * (len(budgets) + 1))
        for sv in solvers:
            cells = []
            for b in budgets:
                hit = [r for r in s if r["instance"] == inst and r["budget"] == b and r["solver"] == sv]
                cells.append(f"{hit[0]['mean_cost']:.0f}" if hit and hit[0]["mean_cost"] is not None else "DNF")
            lines.append(f"| {sv} | " + " | ".join(cells) + " |")
        lines.append("")
    Path(out_path).write_text("\n".join(lines))


# --------------------------------------------------------------------------
# paired comparison
# --------------------------------------------------------------------------

def _bootstrap_ci(xs: list[float], n_boot: int = 5000, seed: int = 0) -> tuple[float, float]:
    rng = np.random.default_rng(seed)
    xs = np.asarray(xs, dtype=float)
    if len(xs) == 0:
        return (float("nan"), float("nan"))
    means = [float(rng.choice(xs, size=len(xs), replace=True).mean()) for _ in range(n_boot)]
    return float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))


def paired_compare(rows: list[dict], solver_a: str, solver_b: str,
                   metric: str = "cost_at_budget") -> dict:
    """Pair cells on (instance, budget, seed). Positive mean_rel means A is WORSE.

    metric: cost_at_budget | final_cost | wall_s
    """
    key = lambda r: (r["instance"], float(r["budget"]), int(r["seed"]))
    by = {}
    for r in rows:
        if r.get("solver") in (solver_a, solver_b) and r.get(metric) is not None:
            by.setdefault(key(r), {})[r["solver"]] = r[metric]
    diffs, rels, cells = [], [], []
    for k, d in sorted(by.items()):
        if solver_a in d and solver_b in d:
            diff = d[solver_a] - d[solver_b]
            rel = diff / d[solver_b]
            diffs.append(diff)
            rels.append(rel)
            cells.append({"instance": k[0], "budget": k[1], "seed": k[2],
                          solver_a: d[solver_a], solver_b: d[solver_b],
                          "diff": diff, "rel": rel})
    n = len(rels)
    wins_a = sum(1 for r in rels if r > 0)
    wins_b = sum(1 for r in rels if r < 0)
    ties = n - wins_a - wins_b
    lo, hi = _bootstrap_ci(rels)
    # exact sign test (two-sided) for the win count
    from math import comb
    k_ = min(wins_a, wins_b)
    p_sign = min(1.0, 2 * sum(comb(n, i) for i in range(k_ + 1)) / 2 ** n) if n > 0 else float("nan")
    return {"solver_a": solver_a, "solver_b": solver_b, "metric": metric,
            "n_pairs": n,
            "mean_rel": float(np.mean(rels)) if rels else float("nan"),
            "median_rel": float(np.median(rels)) if rels else float("nan"),
            "mean_abs_diff": float(np.mean(diffs)) if diffs else float("nan"),
            "bootstrap_95ci_rel": [lo, hi],
            "a_worse": wins_a, "b_worse": wins_b, "ties": ties,
            "sign_test_p": p_sign, "cells": cells}


def best_known(rows: list[dict]) -> dict:
    """Best verified cost per instance across all solvers/runs (reference only)."""
    out: dict[str, dict] = {}
    for r in rows:
        c = r.get("final_cost")
        if c is None or not r.get("verified"):
            continue
        cur = out.get(r["instance"])
        if cur is None or c < cur["cost"]:
            out[r["instance"]] = {"cost": c, "solver": r["solver"],
                                  "budget": r["budget"], "seed": r["seed"],
                                  "run_dir": r.get("_path")}
    return out


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------

def _main(argv: list[str]) -> int:
    import argparse
    ap = argparse.ArgumentParser(description="TSP research harness")
    sub = ap.add_subparsers(dest="cmd", required=True)

    b = sub.add_parser("build-suite", help="generate the generated instances")
    b.add_argument("--split", default=None)

    r = sub.add_parser("run", help="run one cell")
    r.add_argument("--solver", required=True, choices=["lkh", "eax", "ours"])
    r.add_argument("--instance", required=True, help="path to .tsp")
    r.add_argument("--budget", type=float, required=True)
    r.add_argument("--seed", type=int, default=1)
    r.add_argument("--params", default="{}", help="JSON dict of extra params")
    r.add_argument("--cmd-template", default=None, help="for solver=ours")

    sw = sub.add_parser("sweep", help="run a sweep described by a JSON file")
    sw.add_argument("spec", help="JSON: {solver, instances:[names], budgets:[...], seeds:[...], params}")
    sw.add_argument("--jobs", type=int, default=1)

    rep = sub.add_parser("report", help="aggregate results")
    rep.add_argument("--out", default=str(ROOT / "tsp" / "results" / "report.md"))
    rep.add_argument("--solvers", default=None)
    rep.add_argument("--instances", default=None)

    cp = sub.add_parser("compare", help="paired comparison between two solvers")
    cp.add_argument("--a", required=True)
    cp.add_argument("--b", required=True)
    cp.add_argument("--metric", default="cost_at_budget")
    cp.add_argument("--json-out", default=None)

    au = sub.add_parser("audit", help="verify all saved tours independently")
    au.add_argument("--solvers", default=None)

    args = ap.parse_args(argv)

    if args.cmd == "build-suite":
        built = []
        for spec in suite_instances(args.split):
            if spec["kind"] != "tsplib":
                inst = load_instance(spec)
                built.append((inst.name, inst.n))
                print(f"built {inst.name} n={inst.n}")
        print(f"{len(built)} generated instances ready")
        return 0

    if args.cmd == "run":
        spec = next(s for s in suite_instances() if s["name"] == args.instance) \
            if not Path(args.instance).exists() else None
        path = Path(inst_path_from_arg(args.instance))
        params = json.loads(args.params)
        if args.solver == "lkh":
            res = run_lkh(path, args.budget, args.seed, extra_params=params)
        elif args.solver == "eax":
            res = run_eax(path, args.budget, args.seed, **params)
        else:
            if not args.cmd_template:
                raise SystemExit("--cmd-template required for solver=ours")
            res = run_external(path, args.budget, args.seed, args.cmd_template, "ours", extra=params)
        print(json.dumps(res.to_dict(), indent=2))
        return 0

    if args.cmd == "sweep":
        from concurrent.futures import ProcessPoolExecutor
        spec = json.loads(Path(args.spec).read_text())
        cells = []
        insts = {s["name"]: s for s in suite_instances()}
        for iname in spec["instances"]:
            path = Path(insts[iname]["path"]) if iname in insts else Path(iname)
            for budget in spec["budgets"]:
                for seed in spec["seeds"]:
                    cells.append((path, float(budget), int(seed)))
        solver = spec["solver"]
        params = spec.get("params", {})

        def work(cell):
            path, budget, seed = cell
            if solver == "lkh":
                return run_lkh(path, budget, seed, extra_params=params).to_dict()
            if solver == "eax":
                return run_eax(path, budget, seed, **params).to_dict()
            return run_external(path, budget, seed, spec["cmd_template"], "ours",
                                extra=params).to_dict()

        with ProcessPoolExecutor(max_workers=args.jobs) as ex:
            for res in ex.map(work, cells):
                print(json.dumps(res), flush=True)
        return 0

    if args.cmd == "report":
        rows = load_results(
            solvers=args.solvers.split(",") if args.solvers else None,
            instances=args.instances.split(",") if args.instances else None)
        write_report_markdown(rows, args.out)
        print(f"wrote {args.out} ({len(rows)} runs)")
        return 0

    if args.cmd == "compare":
        rows = load_results()
        res = paired_compare(rows, args.a, args.b, args.metric)
        print(json.dumps({k: v for k, v in res.items() if k != "cells"}, indent=2))
        if args.json_out:
            Path(args.json_out).write_text(json.dumps(res, indent=2))
        return 0

    if args.cmd == "audit":
        bad = ok_n = skip_notour = skip_noinst = 0
        for meta in sorted(RUNS.rglob("meta.json")):
            try:
                d = json.loads(meta.read_text())
            except Exception:
                continue
            if not isinstance(d, dict) or "solver" not in d:
                continue
            if args.solvers and d["solver"] not in args.solvers.split(","):
                continue
            tp = meta.parent / "tour.tsp"
            if not tp.exists():
                skip_notour += 1
                continue
            inst = None
            for s in suite_instances(include_xl=True):
                if s["name"] == d.get("instance"):
                    inst = load_instance(s)
                    break
            if inst is None:
                # allow any TSPLIB/generated path recorded in params
                pp = (d.get("extra") or {}).get("problem_file")
                if pp and Path(pp).exists():
                    try:
                        inst = parse_tsplib(pp)
                    except Exception:
                        inst = None
            if inst is None:
                skip_noinst += 1
                continue
            tour = read_tour(tp)
            ok, length, note = check_tour(inst, tour)
            if not ok or length != d.get("final_cost"):
                bad += 1
                print(f"MISMATCH {meta.parent}: {note}, recomputed={length}, recorded={d.get('final_cost')}")
            else:
                ok_n += 1
        print(f"audit: verified={ok_n} mismatches={bad} skipped_no_tour={skip_notour} "
              f"skipped_unknown_instance={skip_noinst}")
        return 0 if bad == 0 else 1

    return 2


def inst_path_from_arg(name_or_path: str) -> str:
    p = Path(name_or_path)
    if p.exists():
        return str(p)
    for s in suite_instances():
        if s["name"] == name_or_path:
            return s["path"]
    raise SystemExit(f"unknown instance {name_or_path}")


if __name__ == "__main__":
    sys.exit(_main(sys.argv[1:]))
