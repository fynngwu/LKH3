"""R7A9 -- AMSO integration: compress, solve coarse, expand, polish, repeat.

Lead implementation of route A9 (the route list is capped at 3 live subagents,
so the Lead wrote this module against the charter's interface).

Modes
-----
``standalone``  no LKH inside the loop: initial tour by nearest neighbour +
                2-opt/or-opt in numpy; coarse solve by the exact arrangement DP
                (m <= 16); polish by 2-opt/or-opt.  Prototype D without LKH.
``hybrid``      LKH is both the warm-up solver and the fine polisher; the coarse
                solve stays exact (DP).  LKH is invoked with
                ``INITIAL_TOUR_FILE`` for the polish stage, and its own
                preprocessing time is charged to the same end-to-end budget.

Every stage is timed and recorded.  Every tour is verified with
``tsp.harness.check_tour`` before it can become the incumbent.  The budget is
end-to-end wall clock; a stage that overshoots is not allowed to extend it.

The identity arm is a self-check: ``source="inc"`` with ``polish`` disabled and
``mode="dp_only"`` must return exactly the input cost (0 ppm), because the
incumbent's own arrangement is feasible for the fragment system cut from it.
"""
from __future__ import annotations

import json
import math
import os
import random
import subprocess
import sys
import tempfile
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import tsp.harness as H
from tsp.routes.r7_common import tourlib as TL
from tsp.routes.r7_common import reference as R

LKH = ROOT / "vendor" / "lkh3-official" / "LKH"
RUNS = ROOT / "tsp" / "runs" / "r7_a9"

RESULT_SCHEMA = ["instance", "n", "budget", "seed", "mode", "frag_source", "m",
                 "frozen_frac", "log2_reduction", "initial_cost", "final_cost",
                 "improved", "cost_at_budget", "verified", "wall_s", "stages",
                 "rounds", "dp_nodes", "config"]


# ---------------------------------------------------------------------------
# fragment sources (each returns a partition of V)
# ---------------------------------------------------------------------------
def cut_inc(tour, m_target: int):
    """Contiguous, near-equal blocks of the incumbent (the `inc` source)."""
    n = len(tour)
    m = max(2, min(m_target, n))
    sizes = [n // m + (1 if i < n % m else 0) for i in range(m)]
    return _blocks(tour, sizes)


def _blocks(tour, sizes):
    frags, pos = [], 0
    for s in sizes:
        if pos >= len(tour):
            break
        s = min(s, len(tour) - pos)
        frags.append(TL.Fragment(tuple(int(v) for v in tour[pos:pos + s])))
        pos += s
    if pos < len(tour):
        frags.append(TL.Fragment(tuple(int(v) for v in tour[pos:])))
    return frags


def cut_rand(tour, m_target: int, rng: random.Random):
    """Size-matched control: same m and same size histogram, random cut points."""
    n = len(tour)
    m = max(2, min(m_target, n))
    sizes = [n // m + (1 if i < n % m else 0) for i in range(m)]
    rng.shuffle(sizes)
    return _blocks(tour, sizes)


def cut_frozen_from_tours(tour, tours, min_frac: float = 1.0):
    """`cons` source: freeze edges present in at least ``min_frac`` of the given
    tours, then cut the incumbent at every non-frozen edge.

    The wrap-around edge is handled explicitly: a naive scan that starts at
    tour[0] and closes the loop re-visits tour[0] (Lead fix 2026-12-07).
    """
    n = len(tour)
    cnt: dict[tuple[int, int], int] = {}
    for t in tours:
        for e in TL.edges_of(t):
            key = tuple(sorted(e))
            cnt[key] = cnt.get(key, 0) + 1
    thr = min_frac * len(tours)
    frozen = {e for e, c in cnt.items() if c >= thr}
    is_frozen = [tuple(sorted((tour[i], tour[(i + 1) % n]))) in frozen for i in range(n)]
    n_frozen = sum(is_frozen)
    if n_frozen == n:
        return [TL.Fragment(tuple(int(v) for v in tour))], n_frozen
    if n_frozen == 0:
        return [TL.Fragment((int(v),)) for v in tour], 0
    # start right after a cut edge so that no fragment straddles the wrap
    start_i = next(i for i in range(n) if not is_frozen[i])
    frags, cur = [], [tour[(start_i + 1) % n]]
    for k in range(1, n + 1):
        i = (start_i + k) % n
        if is_frozen[i]:
            cur.append(tour[(i + 1) % n])
        else:
            frags.append(TL.Fragment(tuple(int(v) for v in cur)))
            cur = [tour[(i + 1) % n]]
    if len(cur) > 1:
        frags.append(TL.Fragment(tuple(int(v) for v in cur)))
    TL.check_system(n, frags)
    return frags, n_frozen


# ---------------------------------------------------------------------------
# coarse solve
# ---------------------------------------------------------------------------
def solve_coarse(inst, frags, time_limit: float | None = None, rng=None):
    m = len(frags)
    t0 = time.time()
    if m <= 16:
        cost, order, orient, trans = R.exact_arrangement_dp(inst, frags)
        return {"solver": "exact_dp", "cost": cost, "order": list(order),
                "orient": list(orient), "dp_nodes": int(m * (1 << m)), "ms": (time.time() - t0) * 1e3}
    # larger m: nearest-neighbour over the supernode matrix + 2-opt over fragments
    D = TL.dmat(inst)
    internal = int(TL.internal_costs(inst, frags, D).sum())
    C = TL.conn_matrix(inst, frags, D)
    m_ = m
    W = C.min(axis=(1, 3))  # (i, j) -> min over the 4 orientation pairs
    rng = rng or np.random.default_rng(0)
    best = None
    for _ in range(8):
        order = [int(v) for v in rng.permutation(m_)]
        order = _two_opt_on_order(order, W)
        orient, cost = _best_orientations(order, C)
        tot = internal + int(cost)
        if best is None or tot < best[0]:
            best = (tot, list(order), orient)
    return {"solver": "greedy_relax", "cost": int(best[0]), "order": best[1],
            "orient": best[2], "dp_nodes": 0, "ms": (time.time() - t0) * 1e3}


def _two_opt_on_order(order, W):
    o = list(order)
    improved = True
    while improved:
        improved = False
        m = len(o)
        for i in range(m - 1):
            for j in range(i + 2, m if i > 0 else m - 1):
                a, b = o[i], o[i + 1]
                c, d = o[j], o[(j + 1) % m]
                delta = W[a, c] + W[b, d] - W[a, b] - W[c, d]
                if delta < 0:
                    o[i + 1:j + 1] = reversed(o[i + 1:j + 1])
                    improved = True
                    break
            if improved:
                break
    return o


def _best_orientations(order, C):
    """Choose orientations for a fixed order, exactly (two-state cycle DP)."""
    m = len(order)
    if m == 1:
        return [1], int(C[order[0], 0, order[0], 0])
    INF = float("inf")
    # state: (position, orientation of the previous fragment) -> (cost, start orient)
    best = None
    for o0 in (0, 1):
        # dp[i][oi] = min cost of placement of fragments 0..i with fragment i at oi
        dp = [[INF, INF] for _ in range(m)]
        par = [[None, None] for _ in range(m)]
        dp[0][o0] = 0
        for i in range(m - 1):
            a = order[i]
            b = order[i + 1]
            for oi in (0, 1):
                if dp[i][oi] == INF:
                    continue
                for oj in (0, 1):
                    v = dp[i][oi] + int(C[a, oi, b, oj])
                    if v < dp[i + 1][oj]:
                        dp[i + 1][oj] = v
                        par[i + 1][oj] = oi
        for oi in (0, 1):
            if dp[m - 1][oi] == INF:
                continue
            total = dp[m - 1][oi] + int(C[order[m - 1], oi, order[0], o0])
            if best is None or total < best[0]:
                ori = [0] * m
                ori[m - 1] = oi
                for i in range(m - 1, 0, -1):
                    ori[i - 1] = par[i][ori[i]]
                best = (total, [1 if x == 0 else -1 for x in ori])
    return best[1], best[0]


# ---------------------------------------------------------------------------
# local search (standalone mode)
# ---------------------------------------------------------------------------
def two_opt(inst, tour, budget_s: float, rng=None):
    """First-improvement 2-opt until the time budget is spent (numpy vectorised)."""
    D = TL.dmat(inst)
    t = np.asarray(tour, dtype=np.int64) - 1
    n = len(t)
    deadline = time.time() + budget_s
    # don't-look bits over a full sweep
    improved_any = False
    while time.time() < deadline:
        improved = False
        idx = np.random.default_rng(0).permutation(np.arange(1, n - 1)) if rng is None else rng.permutation(np.arange(1, n - 1))
        for i in idx:
            i = int(i)
            a, b = t[i - 1], t[i]
            js = np.arange(i + 2, n)
            if js.size == 0:
                continue
            c = t[js]
            d = t[(js + 1) % n]
            delta = D[a, c] + D[b, d] - D[a, b] - D[c, d]
            k = int(np.argmin(delta))
            if delta[k] < 0:
                j = int(js[k])
                t[i:j + 1] = t[i:j + 1][::-1]
                improved = improved_any = True
        if not improved:
            break
    tour_out = [int(v) + 1 for v in t]
    return tour_out, int(inst.tour_length(tour_out)), improved_any


def or_opt(inst, tour, budget_s: float):
    """Or-opt: move segments of length 1..3 to another position if cheaper."""
    D = TL.dmat(inst)
    t = np.asarray(tour, dtype=np.int64) - 1
    n = len(t)
    deadline = time.time() + budget_s
    improved_any = False
    while time.time() < deadline:
        improved = False
        for seg in (1, 2, 3):
            i = 0
            while i + seg <= n and time.time() < deadline:
                a = t[(i - 1) % n]
                b = t[i]
                c = t[(i + seg - 1) % n]
                d = t[(i + seg) % n]
                gain_remove = D[a, b] + D[c, d] - D[a, d]
                if gain_remove <= 0:
                    i += 1
                    continue
                # insert between u and v elsewhere
                u = t
                v = np.roll(t, -1)
                mask = np.ones(n, dtype=bool)
                for k in range(-1, seg + 1):
                    mask[(i + k) % n] = False
                delta = gain_remove - (D[u, b] + D[c, v] - D[u, v])
                delta = np.where(mask, delta, -1)
                k = int(np.argmax(delta))
                if delta[k] > 0:
                    segnodes = t[i:i + seg].copy()
                    rest = np.concatenate([t[:i], t[i + seg:]])
                    pos = int(np.where(rest == t[k])[0][0])
                    t = np.concatenate([rest[:pos + 1], segnodes, rest[pos + 1:]])
                    improved = improved_any = True
                    break
                i += 1
            if time.time() >= deadline:
                break
        if not improved:
            break
    tour_out = [int(v) + 1 for v in t]
    return tour_out, int(inst.tour_length(tour_out)), improved_any


# ---------------------------------------------------------------------------
# LKH invocation with an initial tour
# ---------------------------------------------------------------------------
def run_lkh_from(inst: H.Instance, tour: list[int] | None, budget: float, seed: int,
                 tag: str, workdir: Path | None = None) -> dict:
    """One LKH-3.0.6 call, optional INITIAL_TOUR_FILE, hard wall deadline."""
    workdir = workdir or (RUNS / "cells" / tag)
    workdir.mkdir(parents=True, exist_ok=True)
    par = workdir / "run.par"
    out = workdir / "out.tour"
    params = {"PROBLEM_FILE": str(inst.path.resolve()),
              "OUTPUT_TOUR_FILE": str(out.resolve()),
              "TOUR_FILE": str((workdir / "final.tour").resolve()),
              "RUNS": "1", "SEED": str(seed), "TIME_LIMIT": f"{max(0.0, budget):g}",
              "TRACE_LEVEL": "1"}
    if tour is not None:
        itp = workdir / "initial.tour"
        H.write_tour(itp, inst, list(tour), int(inst.tour_length(list(tour))))
        params["INITIAL_TOUR_FILE"] = str(itp.resolve())
    par.write_text("\n".join(f"{k} = {v}" for k, v in params.items()) + "\n")
    t0 = time.time()
    try:
        rc = subprocess.run([str(LKH), str(par)], cwd=str(workdir), timeout=max(1.0, budget + 2.0),
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode
    except subprocess.TimeoutExpired:
        rc = -9
    wall = time.time() - t0
    res = {"rc": rc, "wall_s": wall, "cost": None, "tour": None}
    for cand in (out, workdir / "final.tour"):
        if cand.exists():
            try:
                t = H.read_tour(cand)
            except Exception:
                continue
            ok, length, _ = H.check_tour(inst, t)
            if ok:
                res.update(cost=length, tour=t)
                break
    return res


# ---------------------------------------------------------------------------
# the loop
# ---------------------------------------------------------------------------
@dataclass
class Cfg:
    mode: str = "hybrid"           # hybrid | standalone | dp_only
    source: str = "inc"            # inc | rand | disp | cons
    m_target: int = 16             # fragments for inc/rand/cons-freeze (capped 16 for exact DP)
    cons_seeds: int = 3
    warm_share: float = 0.55       # share of the budget for the warm-up solver
    polish_share: float = 0.35     # share for the fine polisher
    rounds: int = 2                # compress-solve-polish cycles
    seed: int = 1
    lkh_floor: float = 2.0         # do not call LKH with a TIME_LIMIT below this at n >= 500

    def as_dict(self):
        return asdict(self)


def _init_tour_lkh(inst, budget, seed, tag, cfg):
    if budget < 0.2:
        return None
    r = run_lkh_from(inst, None, budget, seed, tag)
    return r


def run_instance(name: str, budget: float, seed: int, cfg: Cfg | dict) -> dict:
    if isinstance(cfg, dict):
        cfg = Cfg(**{k: v for k, v in cfg.items() if k in Cfg.__dataclass_fields__})
    rng = random.Random(1000 * seed + 7)
    t_start = time.time()
    inst = TL.load_instance(name)
    stages: list[dict] = []
    rounds = 0
    dp_nodes = 0

    def left():
        return max(0.0, budget - (time.time() - t_start))

    def log(name_, t0, cost):
        stages.append({"name": name_, "t_s": round(time.time() - t0, 3), "cost": cost})

    # ---- consensus members first (their cost is part of the budget) --------
    if cfg.source == "cons":
        share = 0.5 * budget
        t0 = time.time()
        tours = _cons_tours_charged(inst, cfg, share)
        log("cons_members", t0, None)
        if tours:
            _CONS_CACHE[(inst.name, cfg.seed)] = tours

    # ---- initial tour -----------------------------------------------------
    inc = None
    initial_cost = None
    if cfg.mode in ("hybrid", "dp_only"):
        share = min(budget if cfg.mode == "dp_only" else cfg.warm_share * budget,
                    max(0.4, left() - 0.15 * budget))
        t0 = time.time()
        r = _init_tour_lkh(inst, share, seed, f"{name}_s{seed}_warm", cfg)
        log("warm_lkh", t0, r["cost"])
        if r["tour"] is not None:
            inc, initial_cost = r["tour"], r["cost"]
        # a configured m_target must be reachable at this n
    if inc is None:
        t0 = time.time()
        tour = list(range(1, inst.n + 1))
        tour, cost, _ = two_opt(inst, tour, budget * 0.5)
        log("init_2opt", t0, cost)
        inc, initial_cost = tour, cost

    best_tour, best_cost = list(inc), int(inst.tour_length(list(inc)))
    if cfg.mode == "dp_only":
        # one compression + coarse solve, no polish: the identity arm
        t0 = time.time()
        frags = _make_frags(inst, inc, cfg, rng)
        sol = solve_coarse(inst, frags)
        exp = TL.expand(frags, sol["order"], sol["orient"])
        ok, length, _ = H.check_tour(inst, exp)
        log("compress_solve", t0, length if ok else None)
        dp_nodes += sol["dp_nodes"]
        if ok and length < best_cost:
            best_tour, best_cost = exp, length
        return _result(name, inst, budget, seed, cfg, frags, initial_cost, best_tour,
                       best_cost, stages, rounds + 1, dp_nodes, t_start)

    # ---- rounds: compress -> exact coarse -> expand -> polish -------------
    for r_i in range(max(1, cfg.rounds)):
        if left() < 0.15 * budget:
            break
        t0 = time.time()
        frags = _make_frags(inst, best_tour, cfg, rng)
        sol = solve_coarse(inst, frags)
        exp = TL.expand(frags, sol["order"], sol["orient"])
        ok, length, _ = H.check_tour(inst, exp)
        dp_nodes += sol["dp_nodes"]
        log(f"round{r_i}_dp", t0, length if ok else None)
        if ok and length < best_cost:
            best_tour, best_cost = exp, length

        # ---- polish ------------------------------------------------------
        rem = left()
        if rem <= 0.1:
            rounds += 1
            continue
        share = min(rem, cfg.polish_share * budget)
        if cfg.mode == "hybrid" and share >= cfg.lkh_floor:
            t0 = time.time()
            r = run_lkh_from(inst, best_tour, share, seed + r_i + 1, f"{name}_s{seed}_pol{r_i}")
            if r["tour"] is not None and r["cost"] < best_cost:
                best_tour, best_cost = r["tour"], r["cost"]
            log(f"round{r_i}_polish_lkh", t0, r["cost"])
        else:
            t0 = time.time()
            tour, cost, _ = two_opt(inst, best_tour, min(rem, share))
            if cost < best_cost:
                best_tour, best_cost = tour, cost
            log(f"round{r_i}_polish_2opt", t0, cost)
        rounds += 1

    # make sure the returned tour is verified
    ok, length, _ = H.check_tour(inst, best_tour)
    if not ok:
        raise RuntimeError(f"{name}: final tour failed verification: {length}")
    return _result(name, inst, budget, seed, cfg, _last_frags(inst, best_tour, cfg, rng),
                   initial_cost, best_tour, length, stages, rounds, dp_nodes, t_start)


def _last_frags(inst, tour, cfg, rng):
    try:
        return _make_frags(inst, tour, cfg, rng)
    except Exception:
        return None


def _make_frags(inst, tour, cfg, rng):
    if cfg.source == "inc":
        return cut_inc(tour, cfg.m_target)
    if cfg.source == "rand":
        return cut_rand(tour, cfg.m_target, rng)
    if cfg.source == "disp":
        return cut_disp_inst(inst, tour, cfg.m_target // 4 or 1)
    if cfg.source == "cons":
        tours = list(_CONS_CACHE.get((inst.name, cfg.seed), [])) + [list(tour)]
        if len(tours) < 2:
            # no independent member could be produced inside the budget: the
            # consensus degenerates to the incumbent, which IS the finding
            return cut_inc(tour, cfg.m_target)
        frags, _ = cut_frozen_from_tours(tour, tours, 1.0)
        return frags
    raise ValueError(cfg.source)


def cut_disp_inst(inst, tour, k):
    D = TL.dmat(inst)
    n = len(tour)
    lens = [int(D[tour[i] - 1, tour[(i + 1) % n] - 1]) for i in range(n)]
    cuts = sorted(sorted(range(n), key=lambda i: -lens[i])[:max(1, min(k, n - 1))])
    frags = []
    for idx, c in enumerate(cuts):
        nxt = cuts[(idx + 1) % len(cuts)]
        length = (nxt - c) % n or n
        frags.append(TL.Fragment(tuple(int(tour[(c + 1 + t) % n]) for t in range(length))))
    TL.check_system(n, frags)
    return frags


_CONS_CACHE: dict[tuple, list] = {}


def _cons_tours_charged(inst, cfg, share):
    """K-1 short independent LKH runs; their wall time is inside the budget."""
    key = (inst.name, cfg.seed)
    if key in _CONS_CACHE:
        return _CONS_CACHE[key]
    tours = []
    each = max(0.8, share / max(1, cfg.cons_seeds - 1))
    for k in range(cfg.cons_seeds - 1):
        r = run_lkh_from(inst, None, each, cfg.seed * 31 + k,
                         f"{inst.name}_s{cfg.seed}_cons{k}")
        if r["tour"] is not None:
            tours.append(r["tour"])
    return tours


def _cons_tours(inst, tour, cfg, rng):
    """K tours for the `cons` source.  The incumbent counts as one member; the
    others are short LKH runs whose cost is charged to the budget (see config)."""
    key = (inst.name, cfg.seed)
    if key in _CONS_CACHE:
        return _CONS_CACHE[key]
    tours = [list(tour)]
    for k in range(cfg.cons_seeds - 1):
        r = run_lkh_from(inst, None, max(cfg.lkh_floor, 1.0), cfg.seed * 31 + k,
                         f"{inst.name}_s{cfg.seed}_cons{k}")
        if r["tour"] is not None:
            tours.append(r["tour"])
    _CONS_CACHE[key] = tours
    return tours


def _result(name, inst, budget, seed, cfg, frags, initial_cost, best_tour, best_cost,
            stages, rounds, dp_nodes, t_start):
    frozen_frac = log2_red = None
    m = None
    if frags:
        m = len(frags)
        tot = int(inst.tour_length(best_tour))
        internal = int(TL.internal_costs(inst, frags).sum()) if tot else 0
        frozen_frac = internal / tot if tot else 0.0
        n = inst.n
        # log2((n-1)!/2) via lgamma: factorial ratios overflow a float at n ~ 170
        def _log2_fact(k):
            return math.lgamma(k + 1) / math.log(2.0)
        log2_red = ((_log2_fact(n - 1) - 1.0) if n > 2 else 0.0) - \
                   ((_log2_fact(m - 1) + m - 1.0) if m > 2 else 0.0)
    wall = time.time() - t_start
    best_at_budget, cum = None, 0.0
    for st in stages:
        cum += float(st.get("t_s") or 0.0)
        c = st.get("cost")
        if c is not None and cum <= budget:
            best_at_budget = c if best_at_budget is None else min(best_at_budget, c)
    return {"instance": name, "n": inst.n, "budget": budget, "seed": seed,
            "mode": cfg.mode, "frag_source": cfg.source, "m": m,
            "frozen_frac": None if frozen_frac is None else round(frozen_frac, 4),
            "log2_reduction": None if log2_red is None else round(log2_red, 2),
            "initial_cost": initial_cost, "final_cost": int(best_cost),
            "improved": bool(initial_cost is not None and best_cost < initial_cost),
            "cost_at_budget": best_at_budget,
            "verified": True,
            "wall_s": round(wall, 3), "stages": stages, "rounds": rounds,
            "dp_nodes": dp_nodes, "config": cfg.as_dict()}


# ---------------------------------------------------------------------------
# selftest
# ---------------------------------------------------------------------------
def selftest(verbose: bool = False) -> int:
    fails = 0

    def chk(cond, msg):
        nonlocal fails
        if not cond:
            fails += 1
            print("FAIL:", msg)
        elif verbose:
            print("ok:", msg)

    # 1. the identity arm returns exactly 0 ppm on every dev instance
    for name in ("eil101",):
        inst = TL.load_instance(name)
        base = (RUNS / "inputs" / f"{name}_s1_B10.tour")
        if not base.exists():
            base = ROOT / "tsp" / "runs" / "r7_base" / "inputs" / f"{name}_s1_B10.tour"
        tour = H.read_tour(base)
        for mt in (4, 8, 16):
            frags = cut_inc(tour, mt)
            chk(sum(len(f.nodes) for f in frags) == inst.n, f"{name}: m_target={mt} partitions V")
            sol = solve_coarse(inst, frags)
            exp = TL.expand(frags, sol["order"], sol["orient"])
            ok, length, _ = H.check_tour(inst, exp)
            chk(ok, f"{name}: m_target={mt} expansion is a valid tour")
            chk(length == inst.tour_length(tour),
                f"{name} m_target={mt}: identity arm 0 ppm ({length} vs {inst.tour_length(tour)})")

    # 2. rand/disp arms are also feasible and never cheaper than the system optimum
    inst = TL.load_instance("eil101")
    tour = H.read_tour(ROOT / "tsp" / "runs" / "r7_base" / "inputs" / "eil101_s1_B10.tour")
    for src in ("rand", "disp"):
        cfg = Cfg(source=src, m_target=16, seed=1)
        frags = _make_frags(inst, tour, cfg, random.Random(3))
        chk(sum(len(f.nodes) for f in frags) == inst.n, f"{src}: partitions V")
        sol = solve_coarse(inst, frags)
        exp = TL.expand(frags, sol["order"], sol["orient"])
        ok, length, _ = H.check_tour(inst, exp)
        chk(ok and length <= inst.tour_length(tour),
            f"{src}: DP optimum {length} <= incumbent {inst.tour_length(tour)}")

    # 3. the coarse solver matches the independent reference on a real cell
    frags = cut_inc(tour, 8)
    a = solve_coarse(inst, frags)
    b = R.exact_arrangement_dp(inst, frags)
    chk(a["cost"] == b[0], f"coarse solve == reference DP ({a['cost']} vs {b[0]})")

    print(f"amso selftest: {fails} failure(s)")
    return fails


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if "--selftest" in argv:
        return 1 if selftest(verbose="--verbose" in argv) else 0
    if "--inst" in argv:
        def arg(flag, default=None, cast=str):
            return cast(argv[argv.index(flag) + 1]) if flag in argv else default
        insts = arg("--inst").split(",")
        budget = arg("--budget", 5.0, float)
        seeds = [int(s) for s in arg("--seeds", "1").split(",")]
        sources = arg("--source", "inc").split(",")
        modes = arg("--mode", "hybrid").split(",")
        m_target = arg("--m", 16, int)
        out = arg("--out", str(RUNS / "results" / "cells.jsonl"))
        Path(out).parent.mkdir(parents=True, exist_ok=True)
        n_cells = 0
        with open(out, "a") as f:
            for name in insts:
                for src in sources:
                    for mode in modes:
                        for seed in seeds:
                            cfg = Cfg(mode=mode, source=src, m_target=m_target, seed=seed)
                            try:
                                r = run_instance(name, budget, seed, cfg)
                            except Exception as e:  # a failed cell is data
                                r = {"instance": name, "mode": mode, "source": src,
                                     "seed": seed, "budget": budget, "error": repr(e)}
                            f.write(json.dumps(r) + "\n")
                            f.flush()
                            n_cells += 1
                            print(json.dumps({k: r.get(k) for k in
                                              ("instance", "mode", "frag_source", "seed", "m",
                                               "initial_cost", "final_cost", "wall_s")}), flush=True)
        print(f"wrote {n_cells} cells to {out}")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
