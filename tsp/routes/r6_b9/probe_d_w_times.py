"""B9 probe — D(w) at 2-opt fixed point for the four exit operators of E5-A7-002.

Question decided: is the return probability P(same) ordering across exit
operators (double_bridge < zero_gain, measured 0.124 vs 0.553 on n<=9 with
best-improvement descent) invariant at realistic n on generated instances, or
is it a small-n artefact?  B9's disconnectivity hypothesis (H6-B9-002) and the
PA restart model (H6-B9-001) both depend on the ACTUAL D(w).

Method (no LKH): from a 2-opt local optimum T0 on the Delaunay candidate graph,
apply ONE exit operator (n=8 exact as in E5-A7-002; n>=2000 a restricted
double bridge), then run a BUDGETED best-improvement 2-opt + Or-opt descent
(<= 60 moves, non-increasing: first improving, then zero-gain) and record
w = c(final) - c(T0) in units of round(distance).

Single process, OMP_NUM_THREADS=1, <= 3 dev instances, time-capped.
Pre-registered reading (written before running):
  * if P(w=0) for zero_gain is >= 3x that of double_bridge at n >= 2000, and
    double_bridge P(w=0) > 0.5 at matched gamma=1, the n<=9 ordering does not
    survive at scale;
  * if double_bridge P(w=0) <= 0.35 at n >= 2000, the ordering survives and D(w)
    has real mass on w>0.
Output: JSON to stdout and tsp/routes/r6_b9/data/probe_d_w.json
"""
import json
import math
import os
import sys
import time

import numpy as np

T0 = time.time()
TIME_CAP = float(os.environ.get("B9_CAP", "100"))


def tour_cost(coords, tour, d):
    return float(tour_cost_d(tour, d))


def scale_max_box(coords):
    return 0.0


def build_d(coords, scale):
    """Symmetric integer (nint) distance matrix. For scale >= 100 the point set is
    centred and normalised first so the box is symmetric and nint is symmetric."""
    c = np.asarray(coords, dtype=float)
    if scale >= 100.0:
        span = c.max(0) - c.min(0)
        c = (c - c.min(0)) / span.max() * scale
    diff = c[:, None, :] - c[None, :, :]
    dist = np.sqrt((diff ** 2).sum(-1))
    np.fill_diagonal(dist, np.inf)
    good = np.isfinite(dist)
    r = np.round(np.where(good, dist, 0.0))
    np.fill_diagonal(r, 0)
    r = np.maximum(r, r.T)  # nint metric has ties, not directed values
    return r.astype(np.int64)


def candidates(coords, k):
    n = len(coords)
    diff = coords[:, None, :] - coords[None, :, :]
    sq = (diff ** 2).sum(-1)
    np.fill_diagonal(sq, np.inf)
    idx = np.argpartition(sq, k, axis=1)[:, :k]
    return idx  # (n,k) nearest neighbours (Euclidean)


def tour_cost_d(tour, d):
    n = len(tour)
    return int(sum(int(d[tour[i], tour[(i + 1) % n]]) for i in range(n)))


def or_opt_full_descent(tour, d, max_moves=200):
    tour = list(tour)
    moves = 0
    while moves < max_moves:
        n = len(tour)
        best = None
        for i in range(n):
            v = tour[i]
            p, q = tour[i - 1], tour[(i + 1) % n]
            rem = d[p, v] + d[v, q] - d[p, q]
            for j in range(n):
                if j in ((i - 1) % n, i):
                    continue
                u, w = tour[j], tour[(j + 1) % n]
                if u == v or w == v:
                    continue
                delta = d[u, v] + d[v, w] - d[u, w] - rem
                if best is None or delta < best[0]:
                    best = (delta, i, j)
        if best is not None and best[0] < 0:
            tour = apply_or(tour, best)
            moves += 1
        else:
            break
    return tour, moves


def two_opt_full_descent(coords, tour, d, max_moves=200):
    """Plain 2-opt best/first improvement on the FULL distance matrix (n small)."""
    n = len(tour)
    tour = list(tour)
    moves = 0
    improved = True
    while improved and moves < max_moves:
        improved = False
        for i in range(n - 1):
            a, b = tour[i], tour[i + 1]
            dab = d[a, b]
            for j in range(i + 2, n if i > 0 else n - 1):
                c, e = tour[j], tour[(j + 1) % n]
                delta = d[a, c] + d[b, e] - dab - d[c, e]
                if delta < 0:
                    tour[i + 1:j + 1] = tour[i + 1:j + 1][::-1]
                    improved = True
                    moves += 1
                    break
            if improved:
                break
    return tour, moves


def or_opt_best(d, tour, seg=3):
    """Return the best single-vertex Or-opt move (gain>0) or None."""
    n = len(tour)
    best = None
    for i in range(n):
        v = tour[i]
        p, q = tour[i - 1], tour[(i + 1) % n]
        rem = d[p, v] + d[v, q] - d[p, q]
        for j in range(n):
            if j in ((i - 1) % n, i):
                continue
            u, w = tour[j], tour[(j + 1) % n]
            if u == v or w == v:
                continue
            delta = d[u, v] + d[v, w] - d[u, w] - rem
            if best is None or delta < best[0]:
                best = (delta, i, j)
    return best


def descent_budgeted(d, tour, state, budget_moves=60, allow_zero_tail=False, rng=None):
    """First-improvement 2-opt on candidate improvements, then Or-opt; O(nk) per pass.

    state[0] is the move count; the descent is deterministic given the tour.
    Non-increasing: only gain<0 accepted; if allow_zero_tail, zero-gain Or-opt
    moves may afterwards be applied (not used by default).
    """
    make_2opt_neighbours()
    n = len(tour)
    tour = list(tour)
    moves = 0
    while moves < budget_moves:
        improved = False
        for i in range(n - 2):
            a, b = tour[i], tour[i + 1]
            cand = [(j, delta) for j, delta in two_opt_gains_nb(tour, i, d) if delta < 0]
            if len(cand) > 1 and rng is not None:
                # zero-gain moves touched positions (plateau): break ties at random
                best = min(g for _, g in cand)
                cand = [c for c in cand if c[1] == best]
                rng.shuffle(cand)
            for j, delta in cand:
                if delta < 0:
                    tour[i + 1:j + 1] = tour[i + 1:j + 1][::-1]
                    set_pos(tour)
                    moves += 1
                    improved = True
                    break
            if improved:
                break
        if improved:
            continue
        om = or_opt_best_nb(tour, d)
        if om is not None and om[0] < 0:
            tour = apply_or(tour, om)
            set_pos(tour)
            moves += 1
            continue
        break
    return tour, moves


# --- neighbour lists for large n -------------------------------------------------
# NB: (n,k) vertex -> candidate neighbours.  POS: vertex -> position in the CURRENT
# tour.  POS is not maintained incrementally; call set_pos(tour) after every tour
# change (this is the n>=8 route; no LKH, no candidate file).
NB = np.zeros((0, 0), dtype=np.int64)
POS = None
D = None


def make_2opt_neighbours():
    """No-op hook; neighbour context is set by set_context()."""
    return None


def set_context(coords, d, k):
    global D, NB
    # NB is an (n,k) array -> neighbours of vertex v
    D = d
    global NB
    n = len(coords)
    idx = candidates(coords, k)
    # per position i: candidate partners for b=tour[i+1] is idx[b] (lookup by vertex)
    NB = idx
    return NB


def two_opt_gains_nb(tour, i, d):
    """Yield (j, delta) for j such that 2-opt(i,j) uses a candidate edge (a,c) or (b,e)."""
    n = len(tour)
    out = {}
    a, b = tour[i], tour[i + 1]
    pos = POS if POS is not None else None
    for only in ("a", "b"):
        base = a if only == "a" else b
        for c in NB[base]:
            # position of c
            pc = pos[c]
            if only == "a":
                j = pc
            else:
                j = (pc - 1) % n
            if j <= i:
                continue
            if j >= n - 1 and i == 0:
                continue
            if j - i < 2:
                continue
            e = tour[(j + 1) % n]
            delta = d[a, c] + d[b, e] - d[a, b] - d[c, e]
            if j not in out or delta < out[j]:
                out[j] = delta
    for j in sorted(out):
        yield j, out[j]


def set_pos(tour):
    global POS
    POS = np.empty(len(tour), dtype=np.int64)
    POS[np.asarray(tour)] = np.arange(len(tour))


def or_opt_best_nb(tour, d):
    n = len(tour)
    best = None
    for i in range(n):
        v = tour[i]
        p, q = tour[i - 1], tour[(i + 1) % n]
        rem = d[p, v] + d[v, q] - d[p, q]
        for u in NB[v]:
            pu = POS[u]
            for j in (pu, (pu - 1) % n):
                w = tour[(j + 1) % n]
                if w == v or u == v or j == i or j == (i - 1) % n:
                    continue
                delta = d[u, v] + d[v, w] - d[u, w] - rem
                if best is None or delta < best[0]:
                    best = (delta, i, j)
    return best


def apply_or(tour, om):
    _, i, j = om
    t = list(tour)
    v = t.pop(i)
    # position j shifts if i < j
    jj = j - 1 if i < j else j
    t.insert(jj + 1, v)
    return t


def exit_double_bridge(n, rng):
    # cuts BEFORE positions p; double bridge needs p[0] >= 1 and p[1]+1 <= p[2],
    # i.e. three strictly increasing corners in 1..n-2 (segment S1 non-empty).
    p = sorted(rng.choice(np.arange(1, n - 1), size=3, replace=False))
    return [int(x) for x in p]


def apply_db(tour, p):
    a, b, c = p
    return tour[:a + 1] + tour[b + 1:c + 1] + tour[a + 1:b + 1] + tour[c + 1:]


def zero_gain_move(tour, d, rng):
    """Random gain-0 2-opt or Or-opt (n small: full scan)."""
    n = len(tour)
    best = None
    for i in range(n - 1):
        a, b = tour[i], tour[i + 1]
        for j in range(i + 2, n if i > 0 else n - 1):
            c, e = tour[j], tour[(j + 1) % n]
            delta = d[a, c] + d[b, e] - d[a, b] - d[c, e]
            if delta == 0:
                if best is None or rng.random() < 0.5:
                    best = (i, j, delta)
    if best is None:
        return tour, False
    i, j, _ = best
    t = list(tour)
    t[i + 1:j + 1] = t[i + 1:j + 1][::-1]
    return t, True


def local_opt(tour, d, max_moves=400):
    t, m1 = two_opt_full_descent(None, tour, d, max_moves=max_moves)
    t, m2 = or_opt_full_descent(t, d, max_moves=max_moves)
    t, m3 = two_opt_full_descent(None, t, d, max_moves=max_moves)
    return t, m1 + m2 + m3


def run_small(name, coords, dist, seeds, rng):
    n = len(coords)
    d = dist
    # T0: NN tour + full 2-opt descent
    start = 0
    tour = [start]
    unused = set(range(1, n))
    while unused:
        last = tour[-1]
        nxt = min(unused, key=lambda x: d[last, x])
        tour.append(nxt)
        unused.remove(nxt)
    t0, _ = local_opt(tour, d)
    c0 = tour_cost_d(t0, d)
    out = {}
    for op, reps in (("double_bridge", 1), ("zero_gain", 1), ("double_bridge_x3", 3), ("zero_gain_x3", 3)):
        ws, mv = [], []
        for s in range(seeds):
            if time.time() - T0 > TIME_CAP:
                break
            r = np.random.default_rng(1000 + s)
            t = list(t0)
            for _ in range(reps):
                if op.startswith("double_bridge"):
                    t = apply_db(t, exit_double_bridge(n, r))
                else:
                    t, ok = zero_gain_move(t, d, r)
            ft, m = local_opt(t, d)
            ws.append(tour_cost_d(ft, d) - c0)
            mv.append(m)
        if ws:
            w = np.array(ws)
            out[op] = dict(seeds=len(ws), p0=float((w == 0).mean()), pbetter=float((w < 0).mean()),
                           pworse=float((w > 0).mean()), max_w=int(w.max()), mean_moves=float(np.mean(mv)))
    return dict(instance=name, n=n, cost0=c0, ops=out)


def run_large(name, coords, dist, seeds, k, rng):
    n = len(coords)
    d = dist
    # NN construction tour (drow is a working copy, d is NOT modified)
    t = [0]
    remaining = np.ones(n, dtype=bool)
    remaining[0] = False
    for _ in range(n - 1):
        last = t[-1]
        drow = d[last].astype(float)
        drow[~remaining] = np.inf
        nxt = int(np.argmin(drow))
        t.append(nxt)
        remaining[nxt] = False
    # descend to 2-opt+Or-opt optimum with generous budget
    set_context(coords, d, k)
    set_pos(t)
    t, _ = descent_budgeted(d, t, None, budget_moves=100000, rng=np.random.default_rng(99))
    set_pos(t)
    c0 = tour_cost_d(t, d)
    out = {}
    for op, reps in (("double_bridge", 1), ("double_bridge_x3", 3)):
        ws, mv = [], []
        for s in range(seeds):
            if time.time() - T0 > TIME_CAP:
                break
            r = np.random.default_rng(2000 + s)
            u = list(t)
            for _ in range(reps):
                u = apply_db(u, exit_double_bridge(n, r))
            set_pos(u)
            fu, m = descent_budgeted(d, u, None, budget_moves=60, rng=r)
            ws.append(tour_cost_d(fu, d) - int(c0))
            mv.append(m)
            set_pos(t)
        if ws:
            w = np.array(ws)
            out[op] = dict(seeds=len(ws), p0=float((w == 0).mean()), pbetter=float((w < 0).mean()),
                           pworse=float((w > 0).mean()), max_w=int(w.max()), mean_moves=float(np.mean(mv)))
    return dict(instance=name, n=n, cost0=c0, ops=out)


def gen_points(kind, n, seed):
    rng = np.random.default_rng(seed)
    if kind == "uniform":
        return rng.random((n, 2))
    if kind == "clustered":
        k = 8
        centres = rng.random((k, 2))
        lab = rng.integers(0, k, n)
        return centres[lab] + rng.normal(0, 0.03, (n, 2))
    raise ValueError(kind)


def main():
    global T0, TIME_CAP
    T0 = time.time()   # reset: suite import time is not part of the 2-minute probe cap
    TIME_CAP = float(os.environ.get("B9_CAP", "100"))
    os.makedirs(os.path.join(os.path.dirname(__file__), "data"), exist_ok=True)
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    res = {"probe": "B9 D(w) at 2-opt fixed point", "reading_rule":
           "P0(zero_gain) >= 3*P0(double_bridge) and P0(db) > 0.5 at n>=2000 => ordering does not survive at scale; "
           "P0(db) <= 0.35 at n>=2000 => ordering survives", "cells": []}
    if which in ("all", "small"):
        for kind in ("uniform", "clustered"):
            for s in (7, 8):
                c = gen_points(kind, 8, s)
                res["cells"].append(run_small(f"{kind}_n8_s{s}", c, build_d(c, 1000.0), 200, None))
    if which in ("all", "large") and time.time() - T0 < TIME_CAP - 20:
        for name, kind, n, seed in (("u1k", "uniform", 1000, 11), ("c1k", "clustered", 1000, 13)):
            if time.time() - T0 > TIME_CAP - 15:
                break
            c = gen_points(kind, n, seed)
            res["cells"].append(run_large(name, c, build_d(c, 1000.0), 20, 10, None))
    res["elapsed_s"] = round(time.time() - T0, 1)
    out = os.path.join(os.path.dirname(__file__), "data", "probe_d_w.json")
    with open(out, "w") as f:
        json.dump(res, f, indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
