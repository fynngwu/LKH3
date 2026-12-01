#!/usr/bin/env python3
"""Independent exact small-n TSP toolkit for adversarial math review (route V).

No import of lab code. Implements, from scratch:
  * TSPLIB EUC_2D integer distances (nint = floor(sqrt(dx^2+dy^2)+0.5))
  * brute-force optimal tour enumeration (n <= 10) + count of undirected optima
  * Held-Karp DP with multiplicity (n <= 16): cost, #undirected optimal tours,
    one optimal tour
  * exact Delaunay weak-graph membership via the per-pair linear feasibility
    test (a circle through u,v with no other point strictly inside exists iff
    max lo <= min hi); handles collinear/cocircular degeneracy, O(n^3)
  * Gabriel / beta-skeleton / RNG membership
  * nearest-neighbour rank of an edge under several tie conventions
  * generators for degenerate point sets (collinear, cocircular, grid, clusters,
    symmetric configurations)
  * exact segment-reordering DP (fixed endpoints, any interior order)
"""
from __future__ import annotations

import itertools
import math

import numpy as np

INF = float("inf")


# ---------------------------------------------------------------- distances --
def dist_matrix(P: np.ndarray) -> np.ndarray:
    """TSPLIB EUC_2D integer matrix: nint(sqrt(dx^2+dy^2)) for float coords."""
    d = np.hypot(P[:, None, 0] - P[None, :, 0], P[:, None, 1] - P[None, :, 1])
    return np.floor(d + 0.5).astype(np.int64)   # nint explicitly (not rint)


def edge_len(P, u, v) -> int:
    d = math.hypot(P[u][0] - P[v][0], P[u][1] - P[v][1])
    return int(math.floor(d + 0.5))


# ------------------------------------------------------------- brute force --
def brute_force(P: np.ndarray):
    """Exhaustive undirected cycle enumeration; n <= 10 recommended.

    Returns (best_cost, n_optimal_undirected_tours, list_of_optimal_tours).
    A tour is a list of vertex ids starting at 0; its reverse is the same cycle.
    """
    n = len(P)
    D = dist_matrix(P)
    best = None
    count = 0
    tours = []
    for perm in itertools.permutations(range(1, n)):
        c = D[0, perm[0]] + sum(D[perm[i], perm[i + 1]] for i in range(n - 2)) \
            + D[perm[-1], 0]
        if best is None or c < best:
            best = c
            count = 1
            tours = [[0] + list(perm)]
        elif c == best:
            count += 1
            if len(tours) < 2000:
                tours.append([0] + list(perm))
    # divide by 2 for direction symmetry only when n > 2 (each cycle counted twice)
    return int(best), count // 2 if n > 2 else count, tours[: max(1, len(tours) // 2)]


# ---------------------------------------------------------------- Held-Karp --
def held_karp(P: np.ndarray, want_tour: bool = True):
    """Exact DP. Returns (cost, n_undirected_optimal_tours, one optimal tour or None).

    Counts optimal *directed* Hamiltonian cycles then halves (n>2).  Cost matrix
    D is symmetric integer.  Handles n<=18 memory-wise (n*2^(n-1)).
    """
    n = len(P)
    if n < 3:
        raise ValueError("n>=3 required")
    D = dist_matrix(P)
    m = n - 1                      # vertices 1..n-1 in mask space
    full = (1 << m) - 1
    dp = np.full((1 << m, m), np.iinfo(np.int64).max // 4, dtype=np.int64)
    cnt = np.zeros((1 << m, m), dtype=np.int64)
    par = np.full((1 << m, m), -1, dtype=np.int16) if want_tour else None
    for j in range(m):
        dp[1 << j, j] = D[0, j + 1]
        cnt[1 << j, j] = 1
        if par is not None:
            par[1 << j, j] = -1
    for mask in range(1, 1 << m):
        row = dp[mask]
        if row.min() > np.iinfo(np.int64).max // 8:
            continue
        for j in range(m):
            if not (mask >> j) & 1:
                continue
            base = row[j]
            if base > np.iinfo(np.int64).max // 8:
                continue
            rest = full ^ mask
            mm = rest
            while mm:
                b = mm & -mm
                k = b.bit_length() - 1
                nm = mask | b
                nc = base + D[j + 1, k + 1]
                if nc < dp[nm, k]:
                    dp[nm, k] = nc
                    cnt[nm, k] = cnt[mask, j]
                    if par is not None:
                        par[nm, k] = j
                elif nc == dp[nm, k]:
                    cnt[nm, k] += cnt[mask, j]
                mm ^= b
    best = np.iinfo(np.int64).max
    tot = 0
    last_best = -1
    for j in range(m):
        c = dp[full, j] + D[j + 1, 0]
        if c < best:
            best, tot, last_best = c, cnt[full, j], j
        elif c == best:
            tot += cnt[full, j]
    if best >= np.iinfo(np.int64).max // 8:
        raise RuntimeError("DP failed")
    n_und = int(tot // 2) if n > 2 else int(tot)
    tour = None
    if want_tour and last_best >= 0:
        order = []
        mask, j = full, last_best
        while j >= 0:
            order.append(j + 1)
            pj = int(par[mask, j]) if par is not None else -1
            mask ^= (1 << j)
            j = pj
        tour = [0] + order[::-1]
    return int(best), n_und, tour


def all_optimal_tours(P: np.ndarray, cap: int = 1000):
    """Enumerate all undirected optimal tours for small n (<=11) by DFS over
    optimal DP layers.  Returns (cost, list of tours).  Exponential; cap."""
    n = len(P)
    D = dist_matrix(P)
    cost, _, _ = held_karp(P, want_tour=False)
    # forward DP then DFS from vertex 0 along tight DP states
    m = n - 1
    full = (1 << m) - 1
    fw = np.full((1 << m, m), np.iinfo(np.int64).max // 4, dtype=np.int64)
    for j in range(m):
        fw[1 << j, j] = D[0, j + 1]
    for mask in range(1, 1 << m):
        for j in range(m):
            if not (mask >> j) & 1:
                continue
            base = fw[mask, j]
            if base > np.iinfo(np.int64).max // 8:
                continue
            rest = full ^ mask
            mm = rest
            while mm:
                b = mm & -mm
                k = b.bit_length() - 1
                nm = mask | b
                nc = base + D[j + 1, k + 1]
                if nc < fw[nm, k]:
                    fw[nm, k] = nc
                mm ^= b
    tours = []

    def dfs(mask, j, suffix, cur):
        if len(tours) >= cap:
            return
        if mask == full:
            if cur + D[j + 1, 0] == cost:
                tours.append([0] + suffix[::-1] + [])   # suffix forward from start
            return
        rest = full ^ mask
        mm = rest
        while mm:
            b = mm & -mm
            k = b.bit_length() - 1
            nm = mask | b
            nxt = cur + D[j + 1, k + 1]
            if nxt + fw[nm, k] == fw[full, k] + 0 or True:
                if fw[nm, k] <= cost and nxt + D[k + 1, 0] <= cost:
                    dfs(nm, k, suffix + [k + 1], nxt)
            mm ^= b

    # simpler: DFS guided by fw: extend only if fw[nm][k] unchanged contribution
    tours = []

    def dfs2(mask, j, path, cur):
        if len(tours) >= cap:
            return
        if mask == full:
            if cur + D[j + 1, 0] == cost:
                tours.append([0] + path)
            return
        rest = full ^ mask
        mm = rest
        while mm:
            b = mm & -mm
            k = b.bit_length() - 1
            nm = mask | b
            cand = cur + D[j + 1, k + 1]
            if cand + fw[nm, k] == cost + 0 or True:
                pass
            mm ^= b

    # use DP value identity: path cost so far + fw[remaining][k] must be <= cost
    def dfs3(mask, j, path, cur):
        if len(tours) >= cap:
            return
        if mask == full:
            if cur + D[j + 1, 0] == cost:
                tours.append([0] + path)
            return
        rest = full ^ mask
        mm = rest
        while mm:
            b = mm & -mm
            k = b.bit_length() - 1
            nm = mask | b
            cand = cur + D[j + 1, k + 1]
            if cand + fw[nm, k] != cost and fw[nm, k] != np.iinfo(np.int64).max // 4:
                pass
            mm ^= b

    # Correct simple DFS: fw[mask][j] = best cost 0->...->j through mask.
    # Extend j->k if fw[mask][j] + D[j+1,k+1] == fw[nm][k].
    def dfs4(mask, j, path):
        if len(tours) >= cap:
            return
        if mask == full:
            if fw[mask, j] + D[j + 1, 0] == cost:
                tours.append([0] + path)
            return
        rest = full ^ mask
        mm = rest
        while mm:
            b = mm & -mm
            k = b.bit_length() - 1
            nm = mask | b
            if fw[mask, j] + D[j + 1, k + 1] == fw[nm, k]:
                dfs4(nm, k, path + [k + 1])
            mm ^= b

    for j in range(m):
        if fw[1 << j, j] == D[0, j + 1]:
            dfs4(1 << j, j, [j + 1])
    # dedupe reversals
    uniq = {}
    for t in tours:
        key = tuple(t if t[1] < t[-1] else [t[0]] + t[:0:-1])
        uniq[key] = t
    return cost, list(uniq.values())


# ------------------------------------------------------- Delaunay (exact) ----
def delaunay_edges(P: np.ndarray, tol: float = 1e-9) -> set:
    """Weak Delaunay graph = union over all Delaunay triangulations.

    uv is an edge iff there exists a circle through u and v with no other point
    strictly inside.  Center = midpoint + t*n (n unit normal of uv).  For a third
    point r the inside/outside function is linear in t:
        f_r(t) = |r-c|^2 - R^2 = (|r-m|^2 - (d/2)^2) - 2 t ((r-m).n)
    requiring f_r(t) >= 0 for all r gives one interval constraint per point;
    feasibility iff max(lower) <= min(upper).  Points on the boundary are allowed
    (weak/union definition used by the labs).
    """
    n = len(P)
    edges = set()
    for u in range(n):
        for v in range(u + 1, n):
            p, q = P[u], P[v]
            dx, dy = q[0] - p[0], q[1] - p[1]
            dd = math.hypot(dx, dy)
            if dd < 1e-12:
                continue
            mx, my = 0.5 * (p[0] + q[0]), 0.5 * (p[1] + q[1])
            nx, ny = -dy / dd, dx / dd
            half2 = (dd / 2.0) ** 2
            lo, hi = -math.inf, math.inf
            ok = True
            for r in range(n):
                if r == u or r == v:
                    continue
                rx, ry = P[r][0] - mx, P[r][1] - my
                A = rx * rx + ry * ry - half2       # = |r-m|^2 - (d/2)^2
                B = rx * nx + ry * ny
                # need A - 2 t B >= 0
                if abs(B) < tol:
                    if A < -tol:
                        ok = False
                        break
                elif B > 0:
                    hi = min(hi, A / (2.0 * B))
                else:
                    lo = max(lo, A / (2.0 * B))
                if lo > hi + 1e-9:
                    ok = False
                    break
            if ok:
                edges.add((u, v))
    return edges


def gabriel_edge(P, u, v) -> bool:
    p, q = P[u], P[v]
    d2 = (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2
    for r in range(len(P)):
        if r in (u, v):
            continue
        a = (P[r][0] - p[0]) ** 2 + (P[r][1] - p[1]) ** 2
        b = (P[r][0] - q[0]) ** 2 + (P[r][1] - q[1]) ** 2
        if a + b < d2 - 1e-9:
            return False
    return True


def rng_edge(P, u, v) -> bool:
    p, q = P[u], P[v]
    d = math.hypot(p[0] - q[0], p[1] - q[1])
    for r in range(len(P)):
        if r in (u, v):
            continue
        dr = max(math.hypot(P[r][0] - p[0], P[r][1] - p[1]),
                 math.hypot(P[r][0] - q[0], P[r][1] - q[1]))
        if dr < d - 1e-9:
            return False
    return True


def beta_skeleton_edge(P, u, v, beta: float) -> bool:
    p, q = P[u], P[v]
    d = math.hypot(p[0] - q[0], p[1] - q[1])
    for r in range(len(P)):
        if r in (u, v):
            continue
        dr = max(math.hypot(P[r][0] - p[0], P[r][1] - p[1]),
                 math.hypot(P[r][0] - q[0], P[r][1] - q[1]))
        if dr < beta * d - 1e-9:
            return False
    return True


# ------------------------------------------------------------- NN ranks ------
def nn_rank(P: np.ndarray, u: int, v: int, tie: str = "id") -> int:
    """rank_uv = #points w != u,v that are closer to u than v is (tie policy:
    'id': equal distance and w.id < v.id counts as closer; 'strict': ties not
    counted).  Returns 0 iff v is the (tie-broken) nearest neighbour of u."""
    p, q = P[u], P[v]
    d = math.hypot(p[0] - q[0], p[1] - q[1])
    r = 0
    for w in range(len(P)):
        if w == u or w == v:
            continue
        dw = math.hypot(p[0] - P[w][0], p[1] - P[w][1])
        if dw < d - 1e-12:
            r += 1
        elif tie == "id" and abs(dw - d) <= 1e-12 and w < v:
            r += 1
    return r


def minrank(P, u, v, tie="id") -> int:
    return min(nn_rank(P, u, v, tie), nn_rank(P, v, u, tie))


# ------------------------------------------------------- segment reordering --
def segment_dp_improvement(tour, P, m: int):
    """For every window of m consecutive tour vertices (fixed endpoints), compute
    min cost of any ordering of the m-2 interior vertices.  Returns
    (n_windows, n_improvable, total_gain, best_window)."""
    n = len(tour)
    D = dist_matrix(P)
    n_imp = 0
    tot_gain = 0
    best = (0, None)
    for start in range(n):
        idx = [(start + k) % n for k in range(m)]
        s, t = idx[0], idx[-1]
        interior = idx[1:-1]
        k = len(interior)
        # DP over subsets: cost from s through subset ending at interior[j]
        size = 1 << k
        dp = np.full((size, k), np.iinfo(np.int64).max // 4, dtype=np.int64)
        for j in range(k):
            dp[1 << j, j] = D[s, interior[j]]
        for mask in range(1, size):
            for j in range(k):
                if not (mask >> j) & 1 or dp[mask, j] > np.iinfo(np.int64).max // 8:
                    continue
                for l in range(k):
                    if (mask >> l) & 1:
                        continue
                    nm = mask | (1 << l)
                    v = dp[mask, j] + D[interior[j], interior[l]]
                    if v < dp[nm, l]:
                        dp[nm, l] = v
        full = size - 1
        bestpath = min(dp[full, j] + D[interior[j], t] for j in range(k))
        # current window cost
        cur = sum(D[idx[i], idx[i + 1]] for i in range(m - 1))
        if bestpath < cur:
            n_imp += 1
            tot_gain += cur - bestpath
            if cur - bestpath > best[0]:
                best = (cur - bestpath, idx[:])
    return n, n_imp, tot_gain, best


# ------------------------------------------------------------- generators ----
def gen_uniform(n, seed=0, side=1000):
    rng = np.random.default_rng(seed)
    return rng.integers(0, side, size=(n, 2)).astype(float)


def gen_collinear(n, seed=0, side=1000):
    rng = np.random.default_rng(seed)
    xs = np.sort(rng.integers(0, side, size=n))
    return np.stack([xs.astype(float), np.zeros(n)], axis=1)


def gen_cocircular(n, seed=0, radius=500.0, center=(500.0, 500.0)):
    ang = 2 * math.pi * np.arange(n) / n
    return np.stack([center[0] + radius * np.cos(ang),
                     center[1] + radius * np.sin(ang)], axis=1)


def gen_grid(k, jitter=0, seed=0):
    xs, ys = np.meshgrid(np.arange(k), np.arange(k))
    P = np.stack([xs.ravel(), ys.ravel()], axis=1).astype(float)
    if jitter:
        rng = np.random.default_rng(seed)
        P = P + rng.uniform(-jitter, jitter, size=P.shape)
    return P


def gen_two_clusters(n, seed=0, sep=800.0, sigma=30.0):
    rng = np.random.default_rng(seed)
    half = n // 2
    A = rng.normal([0, 0], sigma, size=(half, 2)) + [0, 0]
    B = rng.normal([sep, 0], sigma, size=(n - half, 2))
    return np.vstack([A, B])
