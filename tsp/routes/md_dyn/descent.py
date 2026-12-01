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

    # uniform: 3 seeds
    for s in range(3):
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
def descent_map(cost, Ncost, Nidx, op: str):
    """Best- or first-improvement strictly-descending map (fixed points at opt)."""
    m, M = Ncost.shape
    gain = cost[:, None] - Ncost
    ar = np.arange(m)
    if op == "best":
        kmax = gain.argmax(axis=1)
        gmax = gain[ar, kmax]
        target = np.where(gmax > 0, Nidx[ar, kmax], ar)
    elif op == "first":
        mask = gain > 0
        has = mask.any(axis=1)
        first = mask.argmax(axis=1)
        target = np.where(has, Nidx[ar, first], ar)
    else:
        raise ValueError(op)
    # assert strict descent where not fixed
    nonfix = target != ar
    assert np.all(cost[target[nonfix]] < cost[nonfix] - 1e-12)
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


def double_bridge_kicks(t, n, require_4edge=True):
    """All distinct genuine double-bridge tours reachable from tour t.

    Cut 4 edges (positions p1<p2<p3<p4, edges (p,p+1 mod n)); the 4 resulting
    paths are re-concatenated in every order (no path is reversed).  Of the
    4!/4/2 = 3 distinct undirected tours this yields (t itself plus 2), some
    reconnections restore one cut edge and change only 3 edges; those are
    *not* double bridges (they are 3-edge reconnections and much easier moves).
    With require_4edge=True (the classic operator, and the definition used for
    all published M-D numbers) only tours sharing exactly n-4 *undirected*
    edges with t are kept, i.e. exactly 4 edges change.  (Rivest's theorem:
    a k-opt move between two tours has <= k-1 alternating cycles, with equality
    iff vertex-disjoint; for disjoint 4-edge paths the only alternatives are one
    4-cycle = genuine double bridge, or a 2-cycle + a 3-cycle = 3-edge change.)

    BUGFIX 2026-12-02: the filter used to compare *directed* edge sets
    (`_directed_edges`), with two consequences: (a) it kept undirected 3-edge
    reconnections whenever a path came out reversed, and (b) it dropped genuine
    double bridges with reversed paths (n=6 trial 0 of `selftest_kicks`: 5 tours
    kept, 3 of them undirected 3-edge reconnections, one genuine kick missing).
    Since every result is stored as a canonical undirected tour, the set is an
    undirected object and must be filtered undirected (reverse not counted
    twice: `canonical_tour_tuple` + a single `seen` set already dedupe it).
    """
    t = tuple(int(x) for x in t)
    eset = _undirected_edges(t)
    seen = set()
    base = canonical_tour_tuple(t)
    for combo in itertools.combinations(range(n), 4):
        p = list(combo)
        segs = []
        for k in range(4):
            start = (p[k] + 1) % n
            end = p[(k + 1) % 4]
            if k < 3:
                idx = list(range(start, end + 1))
            else:
                idx = list(range(start, n)) + list(range(0, end + 1))
            segs.append([t[i] for i in idx])
        for perm in itertools.permutations(range(4)):
            w = []
            for si in perm:
                w.extend(segs[si])
            if len(w) != n or len(set(w)) != n:
                continue
            c = canonical_tour_tuple(tuple(w))
            if c == base or c in seen:
                continue
            if require_4edge:
                if len(eset & _undirected_edges(c)) != n - 4:
                    continue
            seen.add(c)
    return list(seen)


def transition_graph(attractors, states, codes, D, root, n):
    """Directed kick transition counts between attractors.

    Returns (counts KxK int, kick_fail_rate_post: dict) where counts[i,j] is the
    number of distinct double-bridge kicks of attractor i that descend to j.
    """
    K = len(attractors)
    apos = {int(a): i for i, a in enumerate(attractors)}
    counts = np.zeros((K, K), dtype=np.int64)
    nkick = 0
    for ai, a in enumerate(attractors):
        t = states[a]
        for kick in double_bridge_kicks(t.tolist(), n):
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


def _alternating_cycles(a, b):
    """Alternating-cycle count of the symmetric difference of two tours."""
    diff = {}
    for e in _undirected_edges(a) ^ _undirected_edges(b):
        u, v = e
        diff.setdefault(u, []).append(v)
        diff.setdefault(v, []).append(u)
    seen = set()
    ncyc = 0
    for start in diff:
        if start in seen:
            continue
        ncyc += 1
        stack = [start]
        seen.add(start)
        while stack:
            u = stack.pop()
            for v in diff[u]:
                if v not in seen:
                    seen.add(v)
                    stack.append(v)
    return ncyc


def selftest_kicks(n=6, verbose=True):
    """Independent brute-force check of `double_bridge_kicks`.

    Two independent characterisations, neither of which reuses the enumerator's
    path-concatenation code:
      (i)  U: t and k share exactly n-4 *undirected* edges  (Rivest: for two tours
           the shared edges form disjoint paths; n-4 shared edges -> 4 paths ->
           a single 4-edge replacement, i.e. a genuine double bridge);
      (ii) R: |symdiff(t,k)| = 8 AND the alternating cycles are vertex-disjoint
           (the exact Rivest 4-opt criterion).  U and R must agree.
    Then: the count must equal the combinatorial prediction of exactly 2 per
    4-subset of edges, i.e. 2*C(n,4), and reversing the input tour must give the
    identical set (the kick set is an undirected object: no double counting).

    BUGFIX 2026-12-02: this test previously used *directed* edges
    (`len(dt & _directed_edges(k)) == n-4`), which is not the double-bridge
    characterisation at all: for a kick in which some path is traversed
    backwards every edge of that path looks "changed", so the predicted set
    contained the reversals (6 instead of 3 at n=6: each of the 3 genuine
    kicks counted together with its reversal) and the test failed on its own
    first trial — i.e. it was counting reversed 2-opt-type cycles. The
    enumerator applied the same broken filter, so both were wrong; both now
    use undirected edges.
    """
    states, codes = enumerate_states(n)
    undir = {tuple(int(x) for x in s): _undirected_edges(tuple(int(x) for x in s))
             for s in states}
    expected = 2 * math.comb(n, 4)
    rng = np.random.default_rng(7)
    trials = sorted({int(x) for x in rng.integers(len(states), size=4)})
    for trial, si in enumerate(trials):
        t = tuple(int(x) for x in states[si])
        td = _directed_edges(t)
        got = [tuple(int(x) for x in k) for k in double_bridge_kicks(t, n)]
        got_set = set(got)
        want_u, want_r = set(), set()
        for k, ek in undir.items():
            if k == t:
                continue
            dshared = len(td & _directed_edges(k))   # reported, NOT used
            ushared = len(_undirected_edges(t) & ek)
            if ushared == n - 4:
                want_u.add(k)
            if len(ek ^ undir[t]) == 8 and _alternating_cycles(t, k) == 4:
                want_r.add(k)
        ok_u = got_set == want_u
        ok_r = got_set == want_r
        ok_n2 = len(got) == len(got_set) == expected
        ok_rev = set(double_bridge_kicks(tuple(reversed(t)), n)) == got_set
        if verbose:
            print(f"selftest_kicks n={n} trial={trial}: |got|={len(got)} "
                  f"|U|={len(want_u)} |R|={len(want_r)} expected=2*C(n,4)={expected} "
                  f"U==R={want_u == want_r} got==U={ok_u} got==R={ok_r} "
                  f"no_dupes={ok_n2} reversal_invariant={ok_rev}")
        assert ok_u and ok_r and ok_n2 and ok_rev and want_u == want_r
    if verbose:
        print(f"KICK SELFTEST PASS (n={n}: {len(trials)} tours, {expected} kicks each, "
              "undirected characterisation U == Rivest disjoint-cycle R)")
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
    return rows, trans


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
        return 0
    ns = [int(x) for x in args.n.split(",") if x.strip()]
    ops = [x.strip() for x in args.ops.split(",") if x.strip()]
    fams = None if args.families == "all" else set(args.families.split(","))
    all_rows, all_trans, all_inst = [], [], []
    for n in ns:
        for inst in gen_instances(n):
            if fams and inst["family"] not in fams:
                continue
            print(f"RUN {inst['id']} op={ops} transition={not args.no_transition}", flush=True)
            rows, trans = run_instance(inst, ops, do_transition=not args.no_transition)
            all_rows.extend(rows)
            all_inst.append({"id": inst["id"], "family": inst["family"], "n": n,
                             "seed": inst["seed"], "coords": inst["coords"]})
            if trans is not None:
                all_trans.append(trans[0])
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
    print(f"WROTE {DATA/'descent_stats.csv'} ({len(all_rows)} rows), "
          f"{len(all_trans)} transition graphs", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
