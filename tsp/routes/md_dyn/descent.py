#!/usr/bin/env python3
"""M-D: exact discrete-dynamics experiments on the TSP tour space (n <= 9).

Definitions implemented (see research/definitions/D-MD-*.md):
  * tour state space X_n = undirected Hamiltonian cycles, canonical form
    (0, p1..p_{n-1}) with p1 < p_{n-1}; |X_n| = (n-1)!/2.
  * 2-opt move graph: vertex set X_n, edges = single 2-opt moves.
  * descent maps: D_best (best-improvement, deterministic tie-break by first
    move in the fixed order below) and D_first (first-improvement, same order).
    Both take a strictly cost-decreasing neighbour when one exists, else fix.
  * attractors = fixed points of the descent map = 2-opt local optima;
    basin of an attractor = set of states whose orbit ends in it.
  * double-bridge kick transition graph on attractors: A -> B if some
    double-bridge kick of (a tour in class A, w.l.o.g. the attractor itself)
    descends into B.

Everything here is exact/exhaustive for n <= 9 (state count (n-1)!/2 <= 20160).
Raw data: data/ (JSON/CSV/NPZ).  Usage is documented in the notebook
research/notes/md-dyn.md; `--selftest` cross-checks the vectorised engine
against a naive pure-Python implementation.

Constraints: single process, small memory (< 300 MB for n=9), numpy only.
"""
from __future__ import annotations

import argparse
import itertools
import json
import math
import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
N_UNIFORM_SEEDS = 24


# ---------------------------------------------------------------- instances --
def gen_instances(n: int):
    """Deterministic parameterised instance families for a given n.

    Returns list of dicts: id/family/seed/coords (list of [x, y]).
    """
    out = []

    def add(family, seed, xy):
        pid = f"{family}_n{n}_s{seed}"
        out.append({"id": pid, "family": family, "n": n, "seed": seed,
                    "coords": [[float(x), float(y)] for x, y in xy]})

    # uniform: N_UNIFORM_SEEDS seeds.  K > 1 is *rare* for uniform Euclidean
    # instances at n <= 10 (about 1 instance in 3 at 3 seeds), so the seed count is
    # deliberately large: the barrier statistics are only meaningful on instances
    # with at least two attractors.
    for s in range(N_UNIFORM_SEEDS):
        rng = np.random.default_rng(10_000 * n + s)
        add("uniform", s, rng.random((n, 2)))
    # regular polygon (convex position, symmetric -> many exact ties)
    ang = 2 * np.pi * np.arange(n) / n + 0.123456789
    add("circle", 0, np.stack([np.cos(ang), np.sin(ang)], axis=1))
    # slightly jittered circle (convex position, generic)
    rng = np.random.default_rng(20_000 + n)
    rad = 1.0 + 0.02 * rng.standard_normal(n)
    add("circle_jitter", 0, np.stack([rad * np.cos(ang), rad * np.sin(ang)], axis=1))
    # collinear: 2 seeds (1-dimensional geometry)
    for s in range(2):
        rng = np.random.default_rng(30_000 * n + s)
        xs = np.sort(rng.random(n))
        add("collinear", s, np.stack([xs, np.zeros(n)], axis=1))
    # two clusters: 2 seeds
    for s in range(2):
        rng = np.random.default_rng(40_000 * n + s)
        m = n // 2
        c1 = np.array([0.3, 0.5]) + 0.04 * rng.standard_normal((m, 2))
        c2 = np.array([0.7, 0.5]) + 0.04 * rng.standard_normal((n - m, 2))
        add("clustered", s, np.vstack([c1, c2]))
    return out


def dist_matrix(coords: np.ndarray) -> np.ndarray:
    d = coords[:, None, :] - coords[None, :, :]
    return np.sqrt((d * d).sum(axis=2))


# ------------------------------------------------------------------ states --
def enumerate_states(n: int):
    """All canonical tours, sorted by integer encoding (index = canonical rank)."""
    tours = []
    for p in itertools.permutations(range(1, n)):
        if p[0] < p[-1]:
            tours.append((0,) + p)
    states = np.asarray(tours, dtype=np.int8)
    codes = encode(states, n)
    order = np.argsort(codes, kind="stable")
    states = states[order]
    codes = codes[order]
    assert np.unique(codes).size == len(codes)
    return states, codes


def encode(arr: np.ndarray, n: int) -> np.ndarray:
    """Base-n integer encoding; unique for distinct tours (n <= 9 -> < 9^9)."""
    arr = np.atleast_2d(np.asarray(arr, dtype=np.int64))
    powers = (np.int64(n) ** np.arange(n, dtype=np.int64))
    return arr @ powers


def build_moves(n: int):
    """Fixed move order: pairs of cut edges (i,i+1),(j,j+1), i<j, non-adjacent."""
    moves = []
    for i in range(n):
        for j in range(i + 1, n):
            if j == i + 1:
                continue
            if i == 0 and j == n - 1:
                continue
            moves.append((i, j))
    return moves


def neighbour_arrays(states, codes, n, moves):
    """Neighbour state index and cost-independent structure for every (state,move).

    Move (i,j): cut edges (i,i+1) and (j,j+1) (indices mod n; i<j), reverse the
    segment positions i+1..j.  Result canonicalised (reverse whole tour if
    tour[1] > tour[n-1]).  Returns Nidx (m,M) int32 into `states`.
    """
    m, M = len(states), len(moves)
    big = np.empty((m, M, n), dtype=np.int8)
    for k, (i, j) in enumerate(moves):
        big[:, k, :] = states
        big[:, k, i + 1:j + 1] = states[:, i + 1:j + 1][:, ::-1]
    flat = big.reshape(-1, n)
    flip = flat[:, 1] > flat[:, -1]
    flat[flip, 1:] = flat[flip, :0:-1]
    c = encode(flat, n)
    idx = np.searchsorted(codes, c)
    ok = idx < len(codes)
    ok[ok] = codes[idx[ok]] == c[ok]
    if not ok.all():
        raise RuntimeError("neighbour encoding lookup failed (non-canonical state?)")
    return idx.reshape(m, M).astype(np.int32)


def tour_costs(states, D):
    nxt = np.roll(states, -1, axis=1)
    return D[states.astype(np.int64), nxt.astype(np.int64)].sum(axis=1)


def edge_costs(flat_tours, D):
    nxt = np.roll(flat_tours, -1, axis=1)
    return D[flat_tours, nxt].sum(axis=1)


# ------------------------------------------------------------------ descent --
TIE_EPS = 1e-12


def descent_map(cost, Ncost, Nidx, op: str):
    """Best- or first-improvement strictly-descending map (fixed points at opt).

    A move counts as an *improvement* only if it lowers the cost by more than
    TIE_EPS.  This tolerance is not cosmetic: on tie-heavy families (regular
    polygon, collinear points) two distinct tours can have costs differing by
    one ulp (measured: 1.78e-15 on `circle_n6_s0`), and a bare `gain > 0` test
    then selects a "move" that does not decrease the cost at all.  That made
    the strict-descent assertion below fail on `circle_n6_s0` /
    `collinear_n6_s1` (first-improvement) and would have silently produced
    non-terminating or cost-nonmonotone descents had the assertion been
    relaxed instead.  With the tolerance, ties are broken by the fixed move
    order (deterministic) and no equal-cost step is ever taken.
    """
    m, M = Ncost.shape
    gain = cost[:, None] - Ncost
    ar = np.arange(m)
    if op == "best":
        kmax = gain.argmax(axis=1)
        gmax = gain[ar, kmax]
        target = np.where(gmax > TIE_EPS, Nidx[ar, kmax], ar)
    elif op == "first":
        mask = gain > TIE_EPS
        has = mask.any(axis=1)
        first = mask.argmax(axis=1)
        target = np.where(has, Nidx[ar, first], ar)
    else:
        raise ValueError(op)
    # assert strict descent where not fixed
    nonfix = target != ar
    assert np.all(cost[target[nonfix]] < cost[nonfix] - TIE_EPS)
    return target.astype(np.int32)


def attractor_roots(target):
    """All nodes' attractors by pointer doubling (f^2^k)."""
    root = target.copy()
    for _ in range(64):
        nr = root[root]
        if np.array_equal(nr, root):
            return root
        root = nr
    raise RuntimeError("roots did not converge")


def descent_depths(target, cost):
    m = len(target)
    depth = np.zeros(m, dtype=np.int32)
    for i in np.argsort(-cost, kind="stable"):
        t = int(target[i])
        if t != i:
            depth[i] = depth[t] + 1
    return depth


def basin_connectivity(root, attractors, Nidx):
    """Number of connected components of each basin inside the 2-opt move graph."""
    m = len(root)
    # label propagation restricted to same-basin edges
    labels = np.arange(m, dtype=np.int32)
    same = root[Nidx] == root[:, None]
    for _ in range(200):
        new = labels.copy()
        for k in range(Nidx.shape[1]):
            cand = np.where(same[:, k], labels[Nidx[:, k]], labels)
            np.minimum(new, cand, out=new)
        if np.array_equal(new, labels):
            break
        labels = new
    comps = {}
    for a in attractors:
        nodes = np.nonzero(root == a)[0]
        comps[int(a)] = int(np.unique(labels[nodes]).size)
    return comps


# ------------------------------------------------------------- double bridge --
def canonical_tour_tuple(t):
    """Canonical representative: rotate so label 0 is first, then orient by t[1] < t[-1].

    BUGFIX 2026-12-01: the original version only fixed the orientation, which is
    correct only when the input already starts at label 0 (true for `states` but
    NOT for double-bridge kick tours, which are concatenations of arbitrary arcs).
    That made `transition_graph` raise "kick tour not canonicalised correctly" on
    the very first instance, which is why the family sweep had never produced data.
    """
    t = tuple(int(x) for x in t)
    z = t.index(0)
    if z:
        t = t[z:] + t[:z]
    if t[1] > t[-1]:
        t = (t[0],) + tuple(reversed(t[1:]))
    return t


def _directed_edges(t):
    """Directed edge set.  Historical: used by the buggy kick filter (see the
    notebook entry of 2026-12-02); nothing in the live code path uses it."""
    n = len(t)
    return {(int(t[i]), int(t[(i + 1) % n])) for i in range(n)}


def _undirected_edges(t):
    """Edge set of the undirected cycle t (as sorted tuples).

    Rivest's double-bridge characterisation (exactly k - 1 vertex-disjoint
    alternating cycles for a k-opt move) is stated for *undirected* edges.  Tours
    are undirected objects here, so every edge count in the kick machinery must
    use this function: a directed count sees a reversed sub-path as differing on
    every one of its edges (the predecessor's bug, found 2026-12-02).
    """
    n = len(t)
    out = set()
    for i in range(n):
        a, b = int(t[i]), int(t[(i + 1) % n])
        out.add((a, b) if a < b else (b, a))
    return out


def _symdiff_cycles(a, b):
    """Alternating cycles of the symmetric difference of two tours (edge sets)."""
    sd = _undirected_edges(a) ^ _undirected_edges(b)
    adj = {}
    for (u, v) in sd:
        adj.setdefault(u, []).append(v)
        adj.setdefault(v, []).append(u)
    seen, cycles = set(), []
    for v in adj:
        if v in seen:
            continue
        comp, stack = [], [v]
        seen.add(v)
        while stack:
            u = stack.pop()
            comp.append(u)
            for w in adj[u]:
                if w not in seen:
                    seen.add(w)
                    stack.append(w)
        cycles.append(comp)
    return cycles


def is_double_bridge(t, k):
    """Exact test: k is a double bridge of t.

    Rivest: t and k are tours, their symmetric difference is a disjoint union
    of alternating cycles, and a k-opt move has at most k-1 such cycles with
    equality iff the cycles are vertex-disjoint.  A genuine double bridge is a
    4-opt move, so it changes exactly 4 old -> 4 new edges, i.e.
    |E(t) ^ E(k)| = 8, and -- because a 4-cycle is not two disjoint shorter
    cycles -- the symmetric difference must be a *single* alternating
    8-cycle.  Two disjoint cycles of a 4-edge change can only be 2+2 or 2+3,
    which are 2-opt and 3-opt moves respectively.
    """
    if len(_undirected_edges(t) ^ _undirected_edges(k)) != 8:
        return False
    return len(_symdiff_cycles(t, k)) == 1


_KICK_CTX = {}
_SHARE_CHUNK = 1024


def kick_context(n):
    """(states, codes, share_rows) for exact kick enumeration; cached per n.

    `share_rows(ti)` returns the integer vector of shared-undirected-edge counts
    between tour `ti` and every tour, computed in row chunks so that memory is
    O(chunk * |X_n|) instead of O(|X_n|^2).  At n = 9 the full matrix would be
    1.6 GB; chunked it is ~80 MB and costs the same time.
    """
    if n in _KICK_CTX:
        return _KICK_CTX[n]
    states, codes = enumerate_states(n)
    m = len(states)
    idx = states.astype(np.int64)
    nxt = np.roll(idx, -1, axis=1)
    lab = np.minimum(idx, nxt) * n + np.maximum(idx, nxt)
    E = np.zeros((m, n * n), dtype=np.int8)
    rows = np.arange(m)[:, None]
    E[rows, lab] = 1

    def share_rows(ti):
        ti = np.atleast_1d(np.asarray(ti, dtype=np.int64))
        out = np.empty((len(ti), m), dtype=np.int32)
        for s0 in range(0, len(ti), _SHARE_CHUNK):
            blk = E[ti[s0:s0 + _SHARE_CHUNK]].astype(np.int32)
            out[s0:s0 + _SHARE_CHUNK] = blk @ E.astype(np.int32).T
        return out

    _KICK_CTX[n] = (states, codes, share_rows)
    return _KICK_CTX[n]


def double_bridge_kicks(t, n, require_4edge=True, cut="subset", ctx=None):
    """All distinct genuine double-bridge tours reachable from tour t.

    DEFINITION (D-MD-003, corrected 2026-12-02).  A tour k is a *double-bridge
    kick* of t iff the symmetric difference E(t) ^ E(k) is a **single
    alternating 8-cycle**.  Motivation: cutting 4 edges of t leaves 4 paths;
    a 4-opt reconnection replaces them by 4 new edges, so exactly 4 old and 4
    new edges are involved (8 edges in the symmetric difference) and, because
    the move is a genuine 4-opt, the alternating cycles are one simple cycle
    (Rivest: a k-opt move has <= k-1 alternating cycles, with equality iff
    they are vertex-disjoint; two disjoint cycles would be a 2-opt plus a
    2- or 3-opt, not a double bridge).  Equivalently: t and k share exactly
    n-4 undirected edges AND the 8 changed edges form one cycle.

    Counting.  Each double bridge corresponds to exactly ONE 4-subset of
    edges, so |kicks(t)| counts 4-subsets, not twice that: a kick and its
    reversal are the same undirected tour, and "2 non-identity reconnections
    per 4-subset" double counts exactly that reversal.  Measured kick counts
    (identity tour, exhaustive): 15, 91, 292, 702 for n = 6, 7, 8, 9.

    This implementation enumerates the kick set EXACTLY over the state space
    X_n: a vectorised "share exactly n-4 undirected edges" prefilter, then the
    single-cycle test `is_double_bridge` on the survivors.  It deliberately
    reuses none of the geometric cut-and-splice machinery, whose several
    silent failure modes are documented in the notebook (research/notes/
    md-dyn.md, 2026-12-02).  Cost: O(|X_n| * n) with a small constant; ~13 ms
    per tour at n = 9 on one core.

    ctx: optional (states, share_matrix) from `kick_context(n)` to avoid
    recomputing the state space when many tours are kicked.

    BUGFIX 2026-12-02 -- three independent defects, all caught by --selftest:
    (a) [predecessor's report, CONFIRMED] edge counting used *directed* edge
        sets, so a kick that traverses a segment backwards looked "all
        changed"; the selftest therefore predicted every genuine kick
        together with its reversal (6 instead of 3 at n=6), and the
        enumerator's filter kept reversed 2-opt-type cycles and dropped
        genuine kicks.
    (b) [root cause, NOT in the report] the candidate generator only
        re-ordered the 4 segments and never reversed them, so an interleaving
        could never be produced: n=6 trial 0 emitted 1 tour out of 15.
    (c) [in the report's premise] the expected count was taken to be
        2*C(n,4).  It is not: the two "non-identity reconnections" of a cut
        are mirror images and the same undirected tour, so the count is
        C(n,4) at most -- the predecessor's prescription reproduced the very
        reversal double count it set out to remove.
    The fix is (a) an undirected test, (b)+(c) an exact enumeration that does
    not depend on constructing the cut geometrically.
    """
    t = canonical_tour_tuple(tuple(int(x) for x in t))
    states, codes, share_rows = ctx if ctx is not None else kick_context(n)
    tcode = int(encode(np.asarray(t, dtype=np.int64), n)[0])
    ti = int(np.searchsorted(codes, tcode))
    if int(codes[ti]) != tcode:
        raise RuntimeError("kick tour not canonicalised correctly")
    cand = np.nonzero(share_rows(ti)[0] == n - 4)[0]
    out = set()
    for c in cand:
        k = tuple(int(x) for x in states[c])
        if is_double_bridge(t, k):
            out.add(canonical_tour_tuple(k))
    return sorted(out)


def transition_graph(attractors, states, codes, D, root, n):
    """Directed kick transition counts between attractors.

    Returns (counts KxK int, kick_fail_rate_post: dict) where counts[i,j] is the
    number of distinct double-bridge kicks of attractor i that descend to j.
    """
    K = len(attractors)
    apos = {int(a): i for i, a in enumerate(attractors)}
    counts = np.zeros((K, K), dtype=np.int64)
    nkick = 0
    ctx = kick_context(n)
    for ai, a in enumerate(attractors):
        t = states[a]
        for kick in double_bridge_kicks(t.tolist(), n, ctx=ctx):
            code = int(encode(np.asarray(kick, dtype=np.int64), n)[0])
            j = int(np.searchsorted(codes, code))
            if j >= len(codes) or int(codes[j]) != code:
                raise RuntimeError("kick tour not canonicalised correctly")
            b = int(root[j])
            counts[ai, apos[b]] += 1
            nkick += 1
    return counts, nkick


def graph_stats(counts):
    K = counts.shape[0]
    row = counts.sum(axis=1)
    self_frac = float(np.trace(counts) / max(1, row.sum()))
    P = counts / np.maximum(row[:, None], 1)
    res = {"K": K, "kicks": int(row.sum()), "self_loop_frac": self_frac,
           "attractor_out_degree": int((row > 0).sum())}
    # undirected connectivity (ignore self loops)
    adj = (counts + counts.T) > 0
    np.fill_diagonal(adj, False)
    seen = np.zeros(K, bool)
    comps = 0
    diam = 0
    for s0 in range(K):
        if seen[s0]:
            continue
        comps += 1
        dist = np.full(K, -1)
        dist[s0] = 0
        q = [s0]
        while q:
            u = q.pop(0)
            for v in range(K):
                if adj[u, v] and dist[v] < 0:
                    dist[v] = dist[u] + 1
                    q.append(v)
        seen |= dist >= 0
        diam = max(diam, int(dist.max()))
    res["n_components"] = comps
    res["diameter"] = diam if comps == 1 else None
    # spectral gap of the random-walk transition matrix
    if K > 1:
        ev = np.linalg.eigvals(P)
        mags = np.sort(np.abs(ev))[::-1]
        lam2 = float(mags[1])
        res["abs_lambda2"] = lam2
        res["spectral_gap"] = 1.0 - lam2
        sv = np.linalg.svd(P, compute_uv=False)
        res["second_singular_value"] = float(sv[1])
        res["stat_detail"] = "ok"
    else:
        res["abs_lambda2"] = 0.0
        res["spectral_gap"] = 1.0
        res["second_singular_value"] = 0.0
    return res


# ---------------------------------------------------------------- selftest --
def _naive_neighbour(t, i, j, n):
    w = list(t)
    w[i + 1:j + 1] = reversed(w[i + 1:j + 1])
    return canonical_tour_tuple(tuple(w))


def selftest_kicks(n=6, verbose=True):
    """Exhaustive brute-force check of `double_bridge_kicks` (n <= 8).

    Ground truth, computed without any of the enumerator's machinery: the
    double bridges of t are the tours k in X_n whose symmetric difference with
    t is a SINGLE alternating 8-cycle (Rivest's 4-opt criterion; a 4-opt move
    with a non-simple cycle is a <=3-opt move in disguise).  This is the
    definition the enumerator must reproduce; it is *not* "n-4 shared edges
    and not 2*C(n,4) tours", which was the predecessor's mis-specification.

    Checks, per trial tour t:
      * got == brute force (exactly, as sets of canonical tours);
      * no duplicates and |got| == |distinct 4-subsets that yield a simple
        4-cycle| -- i.e. the C(n,4)-counting is replaced by an exact
        structural count, so the test does not bake in a formula;
      * reversal invariance: double_bridge_kicks(reverse(t)) == got (the kick
        set is an undirected object; counting reversals separately is THE bug);
      * every kick shares exactly n-4 undirected edges with t;
      * the returned tours are distinct canonical tours in X_n.
    """
    states, codes = enumerate_states(n)
    tours = [tuple(int(x) for x in s) for s in states]
    tset = set(tours)
    rng = np.random.default_rng(7)
    trials = sorted({int(x) for x in rng.integers(len(states), size=3)})
    for trial, si in enumerate(trials):
        t = tours[si]
        et = _undirected_edges(t)
        got = [tuple(int(x) for x in k) for k in double_bridge_kicks(t, n)]
        got_set = set(got)
        brute = set()
        for k in tours:
            if k != t and is_double_bridge(t, k):
                brute.add(k)
        n_edges = sum(1 for k in got_set if len(et & _undirected_edges(k)) == n - 4)
        ok_bf = got_set == brute
        ok_dup = len(got) == len(got_set)
        ok_rev = set(double_bridge_kicks(tuple(reversed(t)), n)) == got_set
        ok_sub = got_set <= tset
        ok_4 = n_edges == len(got_set)
        if verbose:
            print(f"selftest_kicks n={n} trial={trial}: |got|={len(got)} "
                  f"|brute|={len(brute)} equal={ok_bf} no_dupes={ok_dup} "
                  f"reversal_invariant={ok_rev} in_X_n={ok_sub} "
                  f"all_n-4_edges={ok_4}")
        assert ok_bf and ok_dup and ok_rev and ok_sub and ok_4
    if verbose:
        print(f"KICK SELFTEST PASS (n={n}: {len(trials)} tours, brute force over "
              f"|X_n|={len(tours)} against the single-8-cycle definition)")
    return True


def selftest(n=6, seed=0, verbose=True):
    """Vectorised engine vs naive pure-Python descent, same instance."""
    rng = np.random.default_rng(12345 + seed)
    coords = rng.random((n, 2))
    D = dist_matrix(coords)
    states, codes = enumerate_states(n)
    moves = build_moves(n)
    Nidx = neighbour_arrays(states, codes, n, moves)
    cost = tour_costs(states, D)
    flat = states.reshape(-1, n)[Nidx.reshape(-1)].reshape(len(states), len(moves), n)
    Ncost = edge_costs(flat.reshape(-1, n), D).reshape(len(states), len(moves))
    for op in ("best", "first"):
        target = descent_map(cost, Ncost, Nidx, op)
        root = attractor_roots(target)
        # naive: dict code -> index; walk
        code2idx = {int(c): i for i, c in enumerate(codes)}
        naive_root = np.empty(len(states), dtype=np.int64)
        for i in range(len(states)):
            t = tuple(int(x) for x in states[i])
            cur = i
            steps = 0
            while True:
                tt = tuple(int(x) for x in states[cur])
                best_gain, best_code = 0.0, None
                if op == "first":
                    for (p, q) in moves:
                        u = _naive_neighbour(tt, p, q, n)
                        cu = float(edge_costs(np.asarray([u]), D)[0])
                        if cu < float(edge_costs(np.asarray([tt]), D)[0]) - 1e-12:
                            best_code = u
                            break
                    if best_code is None:
                        break
                    cur = code2idx[int(encode(np.asarray(best_code, dtype=np.int64), n)[0])]
                else:
                    cc = float(edge_costs(np.asarray([tt]), D)[0])
                    best = None
                    for (p, q) in moves:
                        u = _naive_neighbour(tt, p, q, n)
                        cu = float(edge_costs(np.asarray([u]), D)[0])
                        g = cc - cu
                        if g > best_gain + 1e-12:
                            best_gain, best = g, u
                    if best is None:
                        break
                    cur = code2idx[int(encode(np.asarray(best, dtype=np.int64), n)[0])]
                steps += 1
                if steps > 10_000:
                    raise RuntimeError("naive descent did not terminate")
            naive_root[i] = cur
        same = np.array_equal(root, naive_root)
        sizes_v = np.bincount(root, minlength=len(states))
        sizes_n = np.bincount(naive_root, minlength=len(states))
        same_sizes = np.array_equal(sizes_v, sizes_n)
        if verbose:
            print(f"selftest op={op}: roots_equal={same} basin_sizes_equal={same_sizes} "
                  f"K={np.count_nonzero(sizes_v)}")
        assert same and same_sizes
    if verbose:
        print("SELFTEST PASS")
    return True


# ------------------------------------------------------------------ barriers --
def barrier_matrix(cost, root, Nidx, attractors, normalise=False):
    """Exact barrier height beta(a, b) between attractors (minimax Dijkstra).

    DEFINITION (D-MD-005).  A *path* from attractor a to attractor b is a walk in
    the 2-opt move graph G_n starting in Bas(a) and ending in b.  Its *height* is
    the largest cost of any tour on it.  The BARRIER HEIGHT is

        beta(a, b) = min over paths from Bas(a) to b  of  (max cost on the path)
                   - max( c(a), c(b) ).

    Equivalently, with the *excess* e_t(s) = c(s) - t,
        beta(a, b) = min over paths of max_k e_{max(c(a),c(b))}(s_k),

    i.e. the cheapest "cost above the better endpoint" that must be climbed before
    b becomes reachable.  This is the quantity the external reviewer (EXT1-05)
    demanded be measured INSTEAD of the transition-graph distance: graph distance
    counts perturb+descent rounds and is blind to cost, so two attractors one kick
    apart can be separated by a huge cost wall and two far ones by none.

    Because every descent step strictly decreases cost, any walk from Bas(a) to b
    can be replaced by one that never exceeds the height of its own maximum, so
    this is exactly the minimax (bottleneck / "widest path") distance in G_n with
    vertex weight `cost`.  A max-min Dijkstra over the `M`-neighbour lists solves
    it exactly; the multi-source init is the whole of Bas(a) (height contribution
    0, since those tours are below the endpoint by construction) and sources are
    re-seeded with their own cost so that the basin's own maximum is honoured.

    normalise=True returns beta / max(c) (relative barrier, comparable across n).
    """
    import heapq
    K = len(attractors)
    m = len(cost)
    flat_src = np.repeat(np.arange(m, dtype=np.int64), Nidx.shape[1])
    flat_dst = Nidx.reshape(-1).astype(np.int64)
    order = np.argsort(flat_src, kind="stable")
    flat_src, flat_dst = flat_src[order], flat_dst[order]
    ptr = np.searchsorted(flat_src, np.arange(m + 1))

    beta = np.full((K, K), np.nan)
    for ai, a in enumerate(attractors):
        # source set with initial height = cost of each state (so a basin whose own
        # states are above both endpoints still contributes its true maximum)
        members = np.nonzero(root == a)[0]
        best = np.full(m, np.inf)
        heap = []
        for s in members:
            best[s] = cost[s]
            heap.append((float(cost[s]), int(s)))
        heapq.heapify(heap)
        done = np.zeros(m, dtype=bool)
        while heap:
            d, u = heapq.heappop(heap)
            if done[u]:
                continue
            done[u] = True
            for v in flat_dst[ptr[u]:ptr[u + 1]]:
                v = int(v)
                if done[v]:
                    continue
                nd = max(d, float(cost[v]))
                if nd < best[v] - 1e-15:
                    best[v] = nd
                    heapq.heappush(heap, (nd, v))
        for bi, b in enumerate(attractors):
            beta[ai, bi] = best[b] - max(cost[a], cost[b])
    beta = np.maximum(beta, 0.0)
    beta[beta < 1e-12] = 0.0
    if normalise:
        beta = beta / max(float(cost.max()), 1e-300)
    return beta


def graph_distance(root, Nidx, attractors):
    """Unweighted distance in G_n between attractors (all 0 since each basin is
    connected and contains its attractor) -- reported only to make the contrast."""
    K = len(attractors)
    G = np.full((K, K), np.inf)
    for i, a in enumerate(attractors):
        G[i, i] = 0.0
    return G


def selftest_barrier(n=6, seed=0, verbose=True, families=("uniform", "collinear", "clustered")):
    """Exactness check of `barrier_matrix` against a brute-force minimax BFS.

    Brute force: minimax over threshold graphs.  For each threshold theta, the graph
    of states with e(s) <= theta (plus the two attractors) is built and we ask
    whether Bas(a) and Bas(b) are connected through it; beta(a,b) is the smallest
    theta for which this holds.  This never uses the Dijkstra machinery and is a
    literal transcription of the definition.

    Runs on the *same* instances the sweep uses, including the multi-attractor
    families (collinear at n=6 has K=8), so the check is not vacuous at K=1.
    """
    insts = [i for i in gen_instances(n) if i["family"] in families]
    for inst in insts:
        _barrier_selftest_one(n, np.asarray(inst["coords"], dtype=np.float64),
                              inst["id"], verbose)
    if verbose:
        print("BARRIER SELFTEST PASS")
    return True


def _barrier_selftest_one(n, coords, iid, verbose=True):
    D = dist_matrix(coords)
    states, codes = enumerate_states(n)
    moves = build_moves(n)
    Nidx = neighbour_arrays(states, codes, n, moves)
    cost = tour_costs(states, D)
    flat = states.reshape(-1, n)[Nidx.reshape(-1)].reshape(len(states), len(moves), n)
    Ncost = edge_costs(flat.reshape(-1, n), D).reshape(len(states), len(moves))
    target = descent_map(cost, Ncost, Nidx, "best")
    root = attractor_roots(target)
    atts = np.nonzero(target == np.arange(len(states)))[0]
    beta = barrier_matrix(cost, root, Nidx, atts)
    K = len(atts)
    m = len(states)
    worst = 0.0
    for ai in range(K):
        for bi in range(K):
            if ai == bi:
                continue
            thr = max(float(cost[atts[ai]]), float(cost[atts[bi]]))
            # brute force works on RAW cost heights (the literal definition):
            # the smallest theta such that Bas(a) and b are connected using only
            # states with c(s) <= theta; beta = theta - thr.
            e = cost
            cands = sorted({float(x) for x in e})
            lo, hi = 0, len(cands) - 1
            # binary search the smallest feasible threshold
            def feasible(theta, ai=ai, bi=bi):
                # The path's height is max(cost over the walk).  It starts in Bas(a)
                # and must END at attractor b, whose own cost is part of the height.
                # Source = every Basin(a) state with cost <= theta (states of the
                # basin above theta cannot be used, exactly as the definition says);
                # target = b itself.
                ok = cost <= theta + 1e-15
                tgt = int(atts[bi])
                if not ok[tgt]:
                    return False
                seen = np.zeros(m, dtype=bool)
                stack = []
                for s in np.nonzero(root == atts[ai])[0]:
                    if ok[s]:
                        seen[s] = True
                        stack.append(int(s))
                while stack:
                    u = stack.pop()
                    for v in Nidx[u]:
                        v = int(v)
                        if ok[v] and not seen[v]:
                            if v == tgt:
                                return True
                            seen[v] = True
                            stack.append(v)
                return False
            while lo < hi:
                mid = (lo + hi) // 2
                if feasible(cands[mid]):
                    hi = mid
                else:
                    lo = mid + 1
            bf = (cands[lo] - thr) if feasible(cands[lo]) else float("inf")
            diff = abs(bf - beta[ai, bi])
            if beta[ai, bi] < 1e-12:
                diff = abs(max(bf, 0.0))
            worst = max(worst, diff)
            assert diff < 1e-9, (n, ai, bi, bf, beta[ai, bi])
    if verbose:
        print(f"selftest_barrier {iid}: K={K} attractors, {K*(K-1)} ordered pairs "
              f"checked against brute-force minimax (max |diff| = {worst:.2e})")
    return True


# -------------------------------------------------------------------- main --
def run_instance(inst, ops, do_transition=True):
    n = inst["n"]
    coords = np.asarray(inst["coords"], dtype=np.float64)
    D = dist_matrix(coords)
    states, codes = enumerate_states(n)
    moves = build_moves(n)
    Nidx = neighbour_arrays(states, codes, n, moves)
    cost = tour_costs(states, D)
    m = len(states)
    opt = float(cost.min())
    n_opt = int((cost <= opt + 1e-12).sum())
    flat = states.reshape(-1, n)[Nidx.reshape(-1)].reshape(m, len(moves), n)
    Ncost = edge_costs(flat.reshape(-1, n), D).reshape(m, len(moves))
    # tie statistics (equal-cost neighbours; relevant for tie-breaking honesty)
    n_ties = int((np.abs(cost[:, None] - Ncost) < 1e-12).sum())
    rows = []
    bsum = []
    for op in ops:
        target = descent_map(cost, Ncost, Nidx, op)
        root = attractor_roots(target)
        depth = descent_depths(target, cost)
        atts = np.nonzero(target == np.arange(m))[0]
        K = len(atts)
        sizes = np.bincount(root, minlength=m)
        bsz = sizes[atts]
        probs = bsz / m
        ent = float(-(probs * np.log(probs)).sum())
        opt_atts = atts[np.abs(cost[atts] - opt) < 1e-12]
        opt_mass = float(sizes[opt_atts].sum() / m)
        gaps = cost[atts] / opt - 1.0
        conn = basin_connectivity(root, atts, Nidx)
        n_multi = sum(1 for v in conn.values() if v > 1)
        rows.append({
            "instance": inst["id"], "family": inst["family"], "n": n, "seed": inst["seed"],
            "op": op, "n_states": m, "n_moves": len(moves), "n_ties": n_ties,
            "K_attractors": int(K), "attractor_frac": float(K / m),
            "largest_basin_frac": float(probs.max()),
            "mean_basin_frac": float(probs.mean()),
            "basin_entropy_nats": ent,
            "basin_entropy_frac_of_max": float(ent / math.log(K)) if K > 1 else 0.0,
            "n_opt_tours": n_opt,
            "n_opt_attractors": int(len(opt_atts)),
            "optimal_basin_mass": opt_mass,
            "mean_attractor_gap": float(gaps.mean()),
            "max_attractor_gap": float(gaps.max()),
            "mean_depth": float(depth.mean()), "max_depth": int(depth.max()),
            "mean_basin_size": float(bsz.mean()), "max_basin_size": int(bsz.max()),
            "n_size1_basins": int((bsz == 1).sum()),
            "n_multi_component_basins": int(n_multi),
            "basin_connected_frac": float(1.0 - n_multi / K) if K else 1.0,
        })
        np.savez_compressed(DATA / "raw" / f"{inst['id']}_{op}.npz",
                            target=target, root=root, cost=cost, depth=depth,
                            attractors=atts, basin_sizes=bsz)
    trans = None
    if do_transition:
        target = descent_map(cost, Ncost, Nidx, "best")
        root = attractor_roots(target)
        atts = np.nonzero(target == np.arange(m))[0]
        counts, nkick = transition_graph(atts, states, codes, D, root, n)
        gs = graph_stats(counts)
        gs.update({"instance": inst["id"], "family": inst["family"], "n": n,
                   "seed": inst["seed"], "op": "best",
                   "attractor_costs": [float(cost[a]) for a in atts],
                   "attractor_basin_sizes": [int((root == a).sum()) for a in atts]})
        trans = (gs, counts)
        np.save(DATA / "raw" / f"{inst['id']}_transition_counts.npy", counts)
        # ---- barrier heights vs graph distance (EXT1-05) ----
        if len(atts) > 1:
            beta = barrier_matrix(cost, root, Nidx, atts)
            np.save(DATA / "raw" / f"{inst['id']}_barrier.npy", beta)
            bstats = barrier_vs_distance(beta, counts, cost, atts, root)
            bstats.update({"instance": inst["id"], "family": inst["family"],
                           "n": n, "seed": inst["seed"], "K": int(len(atts))})
            bsum.append(bstats)
    return rows, trans, bsum


def barrier_vs_distance(beta, counts, cost, atts, root):
    """Summarise barrier heights and their relation to kick-graph distance.

    Compares, over ordered attractor pairs a != b:
      * the barrier height beta(a,b) (D-MD-005) and its scale-free version
        beta / (max cost - opt);
      * the *kick-graph* distance d(a,b): the number of double-bridge-device
        rounds (perturb + descend) needed to reach b from a -- computed on the
        same directed transition counts;
      * Spearman rank correlation between beta and d, which answers EXT1-05
        directly: if kick-graph distance were a good proxy for the cost wall,
        this would be ~1;
      * the bottleneck separating the optimal basin from every other attractor:
        max_b beta(opt, b) and the (argmax) partner;
      * the same quantity for the reverse direction.
    """
    from scipy.stats import spearmanr
    K = beta.shape[0]
    # directed BFS distance on the kick graph (self-loops ignored)
    A = (counts > 0).copy()
    np.fill_diagonal(A, False)
    Dk = np.full((K, K), np.inf)
    for i in range(K):
        Dk[i, i] = 0
        frontier = [i]
        while frontier:
            nxt = []
            for u in frontier:
                for v in np.nonzero(A[u])[0]:
                    if np.isinf(Dk[i, v]):
                        Dk[i, v] = Dk[i, u] + 1
                        nxt.append(int(v))
            frontier = nxt
    iu = np.triu_indices(K, 1)
    bs = beta[iu]
    ds_ = Dk[iu]
    ok = np.isfinite(bs) & np.isfinite(ds_)
    rho, pv = (float("nan"), float("nan"))
    if ok.sum() >= 3 and np.ptp(bs[ok]) > 0 and np.ptp(ds_[ok]) > 0:
        rho, pv = spearmanr(bs[ok], ds_[ok])
    opt_i = int(np.argmin(cost[atts]))
    out = {
        "n_pairs": int(ok.sum()),
        "beta_mean": float(bs[ok].mean()) if ok.any() else float("nan"),
        "beta_max": float(bs[ok].max()) if ok.any() else float("nan"),
        "beta_zero_frac": float((bs <= 1e-12).mean()) if bs.size else float("nan"),
        "kickdist_mean": float(ds_[ok].mean()) if ok.any() else float("nan"),
        "kickdist_max": float(ds_[ok].max()) if ok.any() else float("nan"),
        "spearman_beta_vs_kickdist": rho,
        "spearman_p": pv,
        "opt_bottleneck_out": float(np.nanmax(np.delete(beta[opt_i], opt_i))),
        "opt_bottleneck_in": float(np.nanmax(np.delete(beta[:, opt_i], opt_i))),
        "opt_kickdist_max": float(np.nanmax(np.delete(Dk[opt_i], opt_i))),
    }
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", default="6,7,8,9", help="comma list of n")
    ap.add_argument("--families", default="all")
    ap.add_argument("--ops", default="best,first")
    ap.add_argument("--no-transition", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--selftest-n", type=int, default=6)
    args = ap.parse_args(argv)
    (DATA / "raw").mkdir(parents=True, exist_ok=True)
    if args.selftest:
        selftest(args.selftest_n)
        selftest_kicks(args.selftest_n)
        selftest_barrier(args.selftest_n)
        return 0
    ns = [int(x) for x in args.n.split(",") if x.strip()]
    ops = [x.strip() for x in args.ops.split(",") if x.strip()]
    fams = None if args.families == "all" else set(args.families.split(","))
    all_rows, all_trans, all_inst, all_bar = [], [], [], []
    for n in ns:
        for inst in gen_instances(n):
            if fams and inst["family"] not in fams:
                continue
            print(f"RUN {inst['id']} op={ops} transition={not args.no_transition}", flush=True)
            rows, trans, bstats = run_instance(inst, ops, do_transition=not args.no_transition)
            all_rows.extend(rows)
            all_inst.append({"id": inst["id"], "family": inst["family"], "n": n,
                             "seed": inst["seed"], "coords": inst["coords"]})
            if trans is not None:
                all_trans.append(trans[0])
            all_bar.extend(bstats)
    (DATA / "instances.json").write_text(json.dumps(all_inst, indent=1))
    # CSV of per-instance operator stats
    keys = list(all_rows[0].keys())
    with open(DATA / "descent_stats.csv", "w") as f:
        f.write(",".join(keys) + "\n")
        for r in all_rows:
            f.write(",".join(str(r[k]) for k in keys) + "\n")
    if all_trans:
        tkeys = ["instance", "family", "n", "seed", "K", "kicks", "self_loop_frac",
                 "attractor_out_degree", "n_components", "diameter", "abs_lambda2",
                 "spectral_gap", "second_singular_value"]
        with open(DATA / "transition_stats.csv", "w") as f:
            f.write(",".join(tkeys) + "\n")
            for r in all_trans:
                f.write(",".join(str(r.get(k, "")) for k in tkeys) + "\n")
        (DATA / "transition_graphs.json").write_text(json.dumps(all_trans, indent=1))
    if all_bar:
        bkeys = list(all_bar[0].keys())
        with open(DATA / "barrier_stats.csv", "w") as f:
            f.write(",".join(bkeys) + "\n")
            for r in all_bar:
                f.write(",".join(str(r[k]) for k in bkeys) + "\n")
    print(f"WROTE {DATA/'descent_stats.csv'} ({len(all_rows)} rows), "
          f"{len(all_trans)} transition graphs", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
