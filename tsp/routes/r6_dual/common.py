#!/usr/bin/env python3
"""R6 lab shared tooling: run LKH-3 with injected candidate/penalty files, parse its
trace/candidate files, build alternative candidate sets.

Protocol notes (verified from vendor/lkh3-official/SRC):
* `GetTime()` uses getrusage user time => LKH's TIME_LIMIT is CPU-time of the *trial
  loop* (FindTour).  Preprocessing CPU is NOT counted against TIME_LIMIT.
* Candidate creation flow (default ALPHA set type):
      ReadPenalties() fails -> Pi=0 -> ReadCandidates() (maybe) -> Ascent()
      -> GenerateCandidates(MAX_CANDIDATES)
  i.e. with default parameters, a CANDIDATE_FILE that exists is OVERWRITTEN by
  Ascent's own GenerateCandidates(-) call: injection is inert.
* Injection hook that really skips the ascent: use either
    (a) PI_FILE pointing at an existing valid pi file AND CANDIDATE_FILE existing
        (ALPHA path: ReadPenalties ok + ReadCandidates ok -> goto End), or
    (b) CANDIDATE_SET_TYPE = QUADRANT|NN and CANDIDATE_FILE existing
        (branch reads candidates directly, no ascent; Pi stays 0).
  (a) reproduces LKH's own pi values exactly if the pi file was dumped by a
  previous LKH run; then the search trajectory should match the default run
  bit-for-bit (round-trip control).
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

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
TSP = ROOT / "tsp"
sys.path.insert(0, str(TSP))
import harness  # noqa: E402  (parse_tsplib / check_tour / read_tour)

LKH_BIN = ROOT / "vendor" / "lkh3-official" / "LKH"
R6 = ROOT / "tsp" / "routes" / "r6_dual"
RUNS = ROOT / "tsp" / "runs" / "r6dual"
INST_DIR = ROOT / "tsp" / "instances"

DEV = ["eil101", "pr1002", "pr2392", "pcb3038", "fnl4461", "u1k", "u5k", "c1k", "c5k", "g1k"]
GEN = {"u1k", "u5k", "c1k", "c5k", "g1k", "u20k", "c20k", "m5k", "u10k", "c10k",
       "g10k", "m10k", "u50k"}


def inst_path(name: str) -> Path:
    if name in GEN:
        return INST_DIR / "generated" / f"{name}.tsp"
    return ROOT / "data" / "raw" / "instances" / f"TSP-{name}" / f"{name}.tsp"



def pair_dists(inst: harness.Instance, a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Integer TSPLIB distances for 1-based node id arrays a, b (vectorized)."""
    ai = a.astype(np.int64) - 1
    bi = b.astype(np.int64) - 1
    dx = inst.coords[ai, 0] - inst.coords[bi, 0]
    dy = inst.coords[ai, 1] - inst.coords[bi, 1]
    if inst.dist_type == "EUC_2D":
        return np.rint(np.hypot(dx, dy)).astype(np.int64)
    if inst.dist_type == "CEIL_2D":
        return np.ceil(np.hypot(dx, dy)).astype(np.int64)
    if inst.dist_type == "ATT":
        r = np.sqrt((dx * dx + dy * dy) / 10.0)
        t = np.rint(r).astype(np.int64)
        return t + (t < r).astype(np.int64)
    raise ValueError(inst.dist_type)


_inst_cache: dict[str, harness.Instance] = {}


def get_inst(name: str) -> harness.Instance:
    if name not in _inst_cache:
        _inst_cache[name] = harness.parse_tsplib(inst_path(name),
                                                 optimum=harness.TSPLIB_OPT.get(name))
    return _inst_cache[name]


# ---------------------------------------------------------------------------
# LKH runner: one fresh process, wall timeout, CPU time from wait4
# ---------------------------------------------------------------------------

def run_lkh(params: dict, out_dir: Path, cpu: int = 21, wall_timeout: float = 600.0,
            binary: Path | None = None, tag: str = "") -> dict:
    """Run LKH once.  params: LKH parameters (dict).  Returns a record dict."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    par = out_dir / "run.par"
    par.write_text("\n".join(f"{k} = {v}" for k, v in params.items()) + "\n")
    log = out_dir / "solver.log"
    cmd = ["taskset", "-c", str(cpu), str(binary or LKH_BIN), str(par)]
    t0 = time.time()
    with open(log, "wb") as lf:
        p = subprocess.Popen(cmd, stdout=lf, stderr=subprocess.STDOUT,
                             start_new_session=True)
        status = None
        ru = None
        killed = False
        while True:
            pid, st, usage = os.wait4(p.pid, os.WNOHANG)
            if pid == p.pid:
                status, ru = st, usage
                break
            if time.time() - t0 > wall_timeout:
                try:
                    os.killpg(os.getpgid(p.pid), signal.SIGKILL)
                except ProcessLookupError:
                    pass
                killed = True
                pid, st, usage = os.wait4(p.pid, 0)
                status, ru = st, usage
                break
            time.sleep(0.01)
        p.returncode = os.waitstatus_to_exitcode(status) if status is not None else None
    wall = time.time() - t0
    cpu_s = (ru.ru_utime + ru.ru_stime) if ru is not None else float("nan")
    text = log.read_text(errors="replace")
    rec = parse_lkh_log(text)
    rec.update(tag=tag, params=dict(params), out_dir=str(out_dir),
               wall_s=round(wall, 3), cpu_s=round(cpu_s, 3),
               returncode=p.returncode, killed=killed,
               maxrss_kb=(ru.ru_maxrss if ru is not None else None))
    # verify tour
    final_cost = None
    verified = False
    for cand in ("best.tour", "final.tour"):
        tp = out_dir / cand
        if tp.exists():
            try:
                tour = harness.read_tour(tp)
                ok, length, _ = harness.check_tour(get_inst(rec["instance"]), tour) \
                    if rec.get("instance") else (False, None, "")
            except Exception:
                continue
            if ok:
                final_cost, verified = length, True
                rec["tour_file"] = str(tp)
                break
    rec["final_cost"] = final_cost
    rec["verified"] = verified
    (out_dir / "record.json").write_text(json.dumps(rec, indent=1, default=str))
    return rec


EVENT_RE = re.compile(r"^\s*(\*|\s+)\s*(\d+):\s+Cost = (\d+)(?:_(\d+))?,.*?Time = ([0-9.]+) sec")


def parse_lkh_log(text: str) -> dict:
    events = []  # (trial, cost, time_s)  -- improving trials only
    all_trials = 0
    for line in text.splitlines():
        if ": Cost = " in line and "Time = " in line:
            all_trials += 1
            if line.lstrip().startswith("*"):
                m = EVENT_RE.match(line)
                if m:
                    events.append((int(m.group(2)), int(m.group(3)), float(m.group(5))))
    rec = {"events": events, "n_trial_lines": all_trials}
    for key, pat in [
        ("ascent_bestw", r"Ascent: BestW = ([0-9.]+)"),
        ("lower_bound", r"Lower bound = ([0-9.]+)"),
        ("ascent_time", r"Ascent time = ([0-9.]+) sec"),
        ("preproc_time", r"Preprocessing time = ([0-9.]+) sec"),
        ("time_total", r"Time.total = ([0-9.]+)"),
        ("best_cost_min", r"Cost.min = ([0-9.]+)"),
        ("trials_avg", r"Trials.avg = ([0-9.]+)"),
        ("time_limit_exceeded", r"Time limit exceeded"),
    ]:
        m = re.search(pat, text)
        if m:
            rec[key] = float(m.group(1)) if m.groups() else True
    m = re.search(r"PROBLEM_FILE = (\S+)", text)
    if m:
        rec["instance"] = Path(m.group(1)).stem
    return rec


def cost_at(events: list[tuple[int, int, float]], limit: float) -> int | None:
    best = None
    for _, c, t in events:
        if t <= limit + 1e-9:
            best = c if best is None else min(best, c)
    return best


# ---------------------------------------------------------------------------
# candidate-file I/O  (format: n \n node dad ncand (to alpha)* \n ... -1 EOF)
# ---------------------------------------------------------------------------

def read_candfile(path: Path) -> tuple[int, list[int], list[list[tuple[int, int]]]]:
    toks = Path(path).read_text().split()
    pos = 0
    n = int(toks[pos]); pos += 1
    dad = [0] * (n + 1)
    cand: list[list[tuple[int, int]]] = [[] for _ in range(n + 1)]
    while pos < len(toks):
        node = int(toks[pos]); pos += 1
        if node == -1:
            break
        dad[node] = int(toks[pos]); pos += 1
        k = int(toks[pos]); pos += 1
        for _ in range(k):
            to = int(toks[pos]); alpha = int(toks[pos + 1]); pos += 2
            cand[node].append((to, alpha))
    return n, dad, cand


def write_candfile(path: Path, cand: list[list[tuple[int, int]]], dad: list[int] | None = None) -> None:
    n = len(cand) - 1
    dad = dad or [0] * (n + 1)
    with open(path, "w") as f:
        f.write(f"{n}\n")
        for i in range(1, n + 1):
            row = cand[i]
            f.write(f"{i} {dad[i]} {len(row)} ")
            for to, alpha in row:
                f.write(f"{to} {alpha} ")
            f.write("\n")
        f.write("-1\nEOF\n")


def write_pifile(path: Path, pi: np.ndarray) -> None:
    """pi: array of ints (LKH Precision units), index 1..n = node id."""
    n = len(pi) - 1
    with open(path, "w") as f:
        f.write(f"{n}\n")
        for i in range(1, n + 1):
            f.write(f"{i} {int(pi[i])}\n")
        f.write("-1\nEOF\n")


def read_pifile(path: Path) -> np.ndarray:
    toks = Path(path).read_text().split()
    n = int(toks[0])
    pi = np.zeros(n + 1, dtype=np.int64)
    pos = 1
    while pos + 1 < len(toks):
        node = int(toks[pos])
        if node == -1:
            break
        pi[node] = int(toks[pos + 1])
        pos += 2
    return pi


# ---------------------------------------------------------------------------
# candidate-set constructions
# ---------------------------------------------------------------------------

def knn_sets(coords: np.ndarray, k: int, symmetric: bool = False,
             chunk: int = 1024) -> list[list[int]]:
    """k nearest neighbours per node (0-based indices).  O(n^2) blocked numpy."""
    n = len(coords)
    out: list[list[int]] = [None] * n  # type: ignore
    for s in range(0, n, chunk):
        e = min(n, s + chunk)
        d = ((coords[s:e, None, :] - coords[None, :, :]) ** 2).sum(-1)
        idx = np.argpartition(d, kth=min(k, n - 1), axis=1)[:, :k]
        for r in range(e - s):
            i = s + r
            row = idx[r]
            # drop self, sort by distance
            row = row[row != i]
            dd = d[r, row]
            order = np.argsort(dd)
            out[i] = [int(j) for j in row[order]]
            if len(out[i]) > k:
                out[i] = out[i][:k]
    if symmetric:
        adj: list[set[int]] = [set(x) for x in out]
        for i in range(n):
            for j in out[i]:
                adj[j].add(i)
        out = [sorted(s) for s in adj]
    return out


def quadrant_sets(coords: np.ndarray, k_q: int = 1, nearest: int = 1) -> list[list[int]]:
    """Quadrant candidate heuristic in the style of LKH CreateQuadrantCandidateSet:
    for each node, take the nearest node in each of the 4 quadrants around the
    nearest-neighbour edge direction, plus `nearest` nearest neighbours.
    Cheap numpy implementation (blocked, O(n^2))."""
    n = len(coords)
    # nearest neighbour + direction
    knn = knn_sets(coords, max(nearest, 2))
    out: list[list[int]] = [[] for _ in range(n)]
    for i in range(n):
        j = knn[i][0]
        vx, vy = coords[j] - coords[i]
        s = math.hypot(vx, vy)
        if s == 0:
            vx, vy, s = 1.0, 0.0, 1.0
        # orthonormal basis
        ex = np.array([vx / s, vy / s])
        ey = np.array([-vy / s, vx / s])
        rel = coords - coords[i]
        u = rel @ ex
        v = rel @ ey
        for q in range(4):
            if q == 0:
                mask = (u > 0) & (v >= 0)
            elif q == 1:
                mask = (u <= 0) & (v > 0)
            elif q == 2:
                mask = (u < 0) & (v <= 0)
            else:
                mask = (u >= 0) & (v < 0)
            d = np.full(n, np.inf)
            d[mask] = (rel[mask] ** 2).sum(1)
            best = np.argsort(d)[:k_q]
            out[i].extend(int(t) for t in best if t != i)
        out[i] = sorted(set(out[i] + knn[i][:nearest]))
    return out


def mst_path_max_alpha(inst: harness.Instance, dad: np.ndarray, pi: np.ndarray,
                       edges_i: np.ndarray, edges_j: np.ndarray) -> np.ndarray:
    """alpha-nearness of 0-based edges (i,j) w.r.t. a 1-tree dual pi / MST dad.

    LKH semantics (GenerateCandidates.c): transformed cost
    D(i,j) = c_ij + pi_i + pi_j, and alpha(i,j) = D(i,j) - max_{e in MST path(i,j)} D(e).
    `dad`: 0-based parent array, -1 for the root; `pi`: 1..n indexed integer array.
    """
    n = inst.n
    P = pi.astype(np.float64)
    par = np.asarray(dad, dtype=np.int64).copy()
    # transformed edge cost of each node to its dad
    ecost = np.zeros(n, dtype=np.float64)
    has = par >= 0
    ids = np.arange(n)
    ii = np.where(has)[0]
    if len(ii):
        d = pair_dists(inst, ii + 1, par[ii] + 1).astype(np.float64)
        ecost[ii] = d + P[ii + 1] + P[par[ii] + 1]
    LOG = max(1, int(math.ceil(math.log2(max(n, 2)))) + 1)
    up = np.full((LOG, n), -1, dtype=np.int64)
    mx = np.zeros((LOG, n), dtype=np.float64)
    up[0] = np.where(has, par, -1)
    mx[0] = np.where(has, ecost, 0.0)
    # tree depth by walking up (memoised)
    depth = np.full(n, -1, dtype=np.int64)
    for v in range(n):
        if depth[v] >= 0:
            continue
        chain = []
        x = v
        while x >= 0 and depth[x] < 0:
            chain.append(x)
            x = int(par[x])
        base = depth[x] if x >= 0 else -1
        for y in reversed(chain):
            base += 1
            depth[y] = base
    for l in range(1, LOG):
        a = up[l - 1]
        ok = a >= 0
        up[l] = np.where(ok, up[l - 1][np.maximum(a, 0)], -1)
        mx[l] = np.where(ok, np.maximum(mx[l - 1], mx[l - 1][np.maximum(a, 0)]), 0.0)
    a = np.asarray(edges_i, dtype=np.int64).copy()
    b = np.asarray(edges_j, dtype=np.int64).copy()
    best = np.zeros(len(a), dtype=np.float64)
    # lift deeper node
    da, db = depth[a], depth[b]
    swap = da < db
    a[swap], b[swap] = b[swap], a[swap]
    diff = depth[a] - depth[b]
    l = 0
    while diff.max(initial=0) > 0:
        bit = (diff >> l) & 1
        sel = bit.astype(bool)
        if sel.any():
            best[sel] = np.maximum(best[sel], mx[l][a[sel]])
            a[sel] = up[l][a[sel]]
        l += 1
        if l >= LOG:
            break
    neq = a != b
    for l in range(LOG - 1, -1, -1):
        sel = neq & (up[l][a] != up[l][b])
        if sel.any():
            best[sel] = np.maximum(best[sel], np.maximum(mx[l][a[sel]], mx[l][b[sel]]))
            a[sel] = up[l][a[sel]]
            b[sel] = up[l][b[sel]]
    sel = a != b
    if sel.any():
        best[sel] = np.maximum(best[sel], np.maximum(mx[0][a[sel]], mx[0][b[sel]]))
    dij = pair_dists(inst, np.asarray(edges_i) + 1, np.asarray(edges_j) + 1).astype(np.float64)
    dij = dij + P[np.asarray(edges_i) + 1] + P[np.asarray(edges_j) + 1]
    return np.rint(dij - best).astype(np.int64)
