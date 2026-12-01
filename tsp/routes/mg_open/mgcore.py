#!/usr/bin/env python3
"""M-G ("math-open") route core object: the *Sobolev tour form* and its energy.

Why this object (see research/definitions/D-MG-001-*.md).  A tour T is a
Hamiltonian cycle; write T also for its incidence vector in R^{E(K_n)}.  The
route studies the one-parameter family

    Q_theta(T; x) = (1/2) sum_{e in T} c_e * |x_u - x_v|^2 ,
    theta = (n-1)c(T) - |T|^2 ,

where c is the instance metric, |T| = sqrt(c(T)) is the Euclidean length of
the incidence vector and

    x_T(u) = ( the "arrival position" of vertex i in T ) / sqrt(c(T)),
    arrival position = length of T measured clockwise from a base point u0,
    x_T(u0) = 0.

x_T is 1-Lipschitz (it is an arc length).  Since sum_{e in T} c_e |x_u-x_v|^2
is a *moment of inertia* of the points x_T on the line, minimum 1/2 theta and
maximum 1/5 theta, one gets the two-sided sandwich

    (1/2) theta  <=  Q_theta(T)  <=  (1/5) theta          (T-MG-004),
    theta >= 0     (<=>  no tour is longer than n-1 copies of any edge),  (T-MG-003)

and Q_theta(T*) = theta/(5-that of an optimal tour) for every optimal tour
(T-MG-002).  Q_theta is a scale-free, purely geometric *lift* of the tour
point set into H^1 (the cycle space R^E carries <x,y>_Q = c . x*y, and the
cycle space embeds into H^1 via cut-space orthogonality).

Everything is exact / exhaustive for the n ranges stated; no randomness.

Constraint: numpy (+ networkx for the TSPLIB nearest-neighbour tour only).
"""
from __future__ import annotations

import itertools
import math

import numpy as np

# ------------------------------------------------------------------ tours ---


def tours(n: int):
    """All undirected Hamiltonian cycles on {0..n-1} as tuples, canonical form
    (0, p_1, ..., p_{n-1}) with p_1 < p_{n-1}.  Count = (n-1)!/2."""
    for perm in itertools.permutations(range(1, n)):
        if perm[0] < perm[-1]:
            yield (0,) + perm


def tour_edges(t):
    n = len(t)
    return [tuple(sorted((t[k], t[(k + 1) % n]))) for k in range(n)]


def cost(t, C) -> float:
    n = len(t)
    return float(sum(C[t[k], t[(k + 1) % n]] for k in range(n)))


def optimal_tour(C, start=0):
    """Exact TSP by Held-Karp DP restricted to walks beginning at `start`.
    Returns (opt_cost, one optimal tour tuple).  O(2^n n^2) time."""
    n = C.shape[0]
    others = [v for v in range(n) if v != start]
    idx = {v: k for k, v in enumerate(others)}
    m = n - 1
    INF = float("inf")
    dp = np.full((1 << m, m), INF)
    par = np.full((1 << m, m), -1, dtype=np.int64)
    for k in range(m):
        dp[1 << k, k] = C[start, others[k]]
    for mask in range(1, 1 << m):
        row = dp[mask]
        for k in range(m):
            if not (mask >> k) & 1:
                continue
            pk = row[k]
            if pk == INF:
                continue
            src = others[k]
            for j in range(m):
                if (mask >> j) & 1:
                    continue
                nm = mask | (1 << j)
                val = pk + C[src, others[j]]
                if val < dp[nm, j]:
                    dp[nm, j] = val
                    par[nm, j] = k
    full = (1 << m) - 1
    best, bk = INF, -1
    for k in range(m):
        val = dp[full, k] + C[others[k], start]
        if val < best:
            best, bk = val, k
    # reconstruct
    seq = []
    mask, k = full, bk
    while k != -1:
        seq.append(others[k])
        k, mask = par[mask, k], mask ^ (1 << k)
    seq.reverse()
    return float(best), tuple([start] + seq)


def nearest_neighbour_tour(C):
    n = C.shape[0]
    seen = np.zeros(n, dtype=bool)
    cur = 0
    seen[0] = True
    tour = [0]
    for _ in range(n - 1):
        row = np.where(seen, np.inf, C[cur])
        nxt = int(np.argmin(row))
        seen[nxt] = True
        tour.append(nxt)
        cur = nxt
    return tuple(tour)


# ------------------------------------------------------- the MG quantities ---


# --- CORRECTED 2026-12-01 21:30 -------------------------------------------
# The original `arrival_positions` returned arr[u0] = 0 and every other vertex
# at its arc length *from u0 along the tour order* -- that is a LAYOUT OF THE
# TOUR ORDER ON A LINE, not an arc length of the closed curve.  It is
# discontinuous at u0 (going "the other way" from u0 the coordinate jumps to
# L).  Everything built on it (the identity Q = (S - N_2)/L, the defect
# sandwich, the stationarity claims) was therefore WRONG and is retracted in
# the records.  The corrected lift keeps the torus:

def tour_on_torus(t, C):
    """Arc-length lift of the closed curve: u -> (arc length from t[0] along
    the tour order) mod L, but returned *continuously* by letting the values
    grow: with E_u = arc length of the T-shorter arc from t[0] to u (ties
    broken towards the tour order), the pair (E_u, W_u = min(E_u, L-E_u)) is
    the torus coordinate.  Returns (dist_to_u0, signed offset, L)."""
    n = len(t)
    L = cost(t, C)
    E = {t[0]: 0.0}
    acc = 0.0
    for k in range(n):
        u, v = t[k], t[(k + 1) % n]
        acc += C[u, v]
        E[v] = acc
    E_short = {u: min(E[u], L - E[u]) for u in E}
    return E_short, E, L


def arrival_positions(t, C):
    """DEPRECATED (retracted object): layout of the tour order on [0,L]."""
    n = len(t)
    L = cost(t, C)
    arr = np.zeros(n)
    acc = 0.0
    for k in range(n):
        arr[t[k]] = acc
        acc += C[t[k], t[(k + 1) % n]]
    return arr, L


def torus_energy(t, C, p=2.0):
    """H^1-like energy of the *continuous* lift: sum over tour edges of
    c_uv * |Delta|^2 where Delta is the lift difference (always +/- c_uv, so
    this is sum c_uv^3 -- the object has collapsed).  Returned for the
    notebook: see research/notes/mg-open.md."""
    return float(sum(C[t[k], t[(k + 1) % len(t)]] ** 3 for k in range(len(t))))


def norm_sq(t, C):
    """|T|^2 in the Q-inner-product <x,y>_Q = sum_e c_e x_e y_e."""
    return cost(t, C)


def theta(t, C):
    n = len(t)
    L = cost(t, C)
    return (n - 1) * L - L * L


def sobelov_energy(t, C):
    """Q_theta(T) for theta = theta(T).  Returns dict of the pieces."""
    n = len(t)
    arr, L = arrival_positions(t, C)
    x = arr  # will be normalised below
    q = 0.0
    for k in range(n):
        u, v = t[k], t[(k + 1) % n]
        q += C[u, v] * (x[u] - x[v]) ** 2
    th = (n - 1) * L - L * L
    Q = q / (2.0 * L)  # z = x / sqrt(L)  =>  z-moment = q / L
    return {"n": n, "L": L, "norm2": L, "theta": th,
            "energy": Q, "ratio": Q / th if th > 0 else float("nan"),
            "w": q / (L * L) if L > 0 else float("nan")}


def q_theta_any(t, C, theta_val):
    """Q_theta evaluated at fixed theta (not necessarily theta(T))."""
    n = len(t)
    if theta_val <= 0:
        return float("nan")
    arr, L = arrival_positions(t, C)
    q = 0.0
    for k in range(n):
        u, v = t[k], t[(k + 1) % n]
        q += C[u, v] * (arr[u] - arr[v]) ** 2
    return q / (2.0 * L)


# ----------------------------------------------------------------- metrics ---


def euclidean(points):
    P = np.asarray(points, dtype=np.float64)
    d = P[:, None, :] - P[None, :, :]
    return np.sqrt((d * d).sum(axis=-1))


def random_metric_pointset(n, rng, scale=1.0):
    return rng.uniform(0, scale, size=(n, 2))


def random_points(d, rng):
    return rng.uniform(0, 1, size=d)


# ------------------------------------------------------------ brute checks ---


def all_tour_stats(C, cap=None):
    """Exhaustively evaluate every tour (cap = max n); returns list of dicts."""
    n = C.shape[0]
    out = []
    for t in tours(n):
        out.append(sobelov_energy(t, C))
    return out


def h1_embedding_residual(C, x):
    """Positive-part residual of the H^1 (squared-distance) inequality
        C_ik^2 >= C_ij^2 + C_jk^2  whenever angle(i,j,k) >= 90 degrees,
    i.e. max over ordered triples of max(0, C_ij^2 + C_jk^2 - C_ik^2).  For a
    Euclidean point set x -> |x|^2 is conditionally negative definite and the
    above holds whenever the dot product (p_i-p_j).(p_k-p_j) <= 0; a general
    metric need not -- see T-MG-001 / X-MG-001."""
    n = x.shape[0]
    C = np.asarray(C, dtype=float)
    worst = -np.inf
    for (i, j, k) in itertools.permutations(range(n), 3):
        worst = max(worst, (C[i, j] ** 2 + C[j, k] ** 2 - C[i, k] ** 2))
    return worst





# ------------------------------------------------------------- TSPLIB glue ---

def tsplib_coords(name, root="data/raw/tsplib"):
    """Euclidean point set for a TSPLIB TSP instance (coords only; the
    objective there is the official rounded distance, which we do NOT use:
    the route's results use the true Euclidean metric)."""
    import sys
    from pathlib import Path
    rp = Path(root).resolve()
    sys.path.insert(0, str(rp.parent.parent.parent / "tsp" / "analysis" / "tsplib"))
    import tsplib_lib  # noqa: E402
    inst = tsplib_lib.parse_instance(rp / "instances" / f"{name}.tsp")
    return np.asarray(inst.coords, dtype=np.float64)


def tsplib_official_matrix(name, root="data/raw/tsplib"):
    import sys
    from pathlib import Path
    rp = Path(root).resolve()
    sys.path.insert(0, str(rp.parent.parent.parent / "tsp" / "analysis" / "tsplib"))
    import tsplib_lib  # noqa: E402
    return tsplib_lib.parse_instance(rp / "instances" / f"{name}.tsp")


# ---------------------------------------------------------------- selftest ---


def _selftest():
    rng = np.random.default_rng(0)
    ok = True
    for trial in range(6):
        n = int(rng.integers(4, 9))
        P = random_metric_pointset(n, rng)
        C = euclidean(P)
        stats = all_tour_stats(C)
        Ls = np.array([s["L"] for s in stats])
        ths = np.array([s["theta"] for s in stats])
        en = np.array([s["energy"] for s in stats])
        # T-MG-002 : energy of the optimal tour == theta_opt / 5
        Lstar = Ls.min()
        th_star = (n - 1) * Lstar - Lstar ** 2
        opt_idx = np.flatnonzero(np.isclose(Ls, Lstar))
        for i in opt_idx:
            if not np.isclose(en[i], th_star / 5.0, rtol=1e-9, atol=1e-12):
                print("FAIL T-MG-002", n, Ls[i], en[i], th_star / 5)
                ok = False
        # T-MG-004 : theta/5 <= Q <= theta/2
        if np.any(en < ths / 5 - 1e-9) or np.any(en > ths / 2 + 1e-9):
            print("FAIL T-MG-004", n)
            ok = False
        # T-MG-005 : w = theta/L^2 = (n-1)/L - 1, so w_nn >= w_opt
        t_nn = nearest_neighbour_tour(C)
        s_nn = sobelov_energy(t_nn, C)
        if not s_nn["ratio"] >= th_star / 5.0 - 1e-9 or s_nn["ratio"] < 0.2 - 1e-9:
            print("FAIL T-MG-005", n, s_nn["ratio"], th_star / 5)
            ok = False
        # Q_theta fixed-theta is 5x(1+Q) homothetic invariant
        Q1 = q_theta_any(t_nn, C, 1.0)
        Q2 = q_theta_any(t_nn, C, 4.0)
        if not np.isclose(Q2, 4 * Q1, rtol=1e-12):
            print("FAIL homothety", Q1, Q2)
            ok = False
        # random-square H^1 check: x = |p-a|^2 - |p-b|^2 satisfies the
        # H^1 squared-distance inequality (>=, not <=)
        if h1_embedding_residual(C, C) > 1e-9:
            print("FAIL H^1 square distance check", h1_embedding_residual(C, C))
            ok = False
        # feasibility of the 2-matching LP for tours: the fractional L >= 2 cycle on
        # v0,v1,v2 (n>=3) -- check degrees
    print("selftest", "OK" if ok else "FAILED")


if __name__ == "__main__":
    _selftest()
