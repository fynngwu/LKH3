#!/usr/bin/env python3
"""M-E (task-15): Held-Karp 1-tree Lagrangian dual, alpha-nearness, certified
edge-exclusion machinery.  Pure numpy/scipy; n small (<~300) unless noted.

Conventions (matching LKH-3 source, vendor/lkh3-official/SRC/C.c, Ascent.c,
Minimum1TreeCost.c, GenerateCandidates.c):
  * transformed cost  r^pi(i,j) = c_ij + pi_i + pi_j   (Pi added to distances)
  * 1-tree: spanning tree + one extra edge.  Standard Held-Karp form with
    special node v: spanning tree on V\\{v} + two edges at v.
  * objective  LB(pi) = min_{1-tree T} sum_{e in T} r^pi(e) - 2*sum_i pi_i.
  * subgradient ascent: pi_i += t*(deg_i - 2)  (LKH: Pi += T*(7*V+3*LastV)/10)
"""
from __future__ import annotations

import itertools
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tsp" / "routes" / "r6_dual"))
sys.path.insert(0, str(ROOT / "tsp"))
import harness  # noqa: E402
import common as C  # noqa: E402


# ---------------------------------------------------------------------------
# exact optimum: Held-Karp DP (n <= ~16), returns value and one optimal tour
# ---------------------------------------------------------------------------

def held_karp(dp: np.ndarray, start: int = 0):
    """Exact optimal tour for symmetric distance matrix dp (n x n), O(2^n n^2)."""
    n = len(dp)
    assert n >= 2
    nodes = [i for i in range(n) if i != start]
    m = n - 1
    INF = np.inf
    # cost over subsets of `nodes`, indexed by bitmask
    size = 1 << m
    f = np.full((size, m), INF, dtype=np.float64)
    par = np.full((size, m), -1, dtype=np.int8)
    for k in range(m):
        f[1 << k, k] = dp[start, nodes[k]]
    for mask in range(1, size):
        row = f[mask]
        idx = np.nonzero(np.isfinite(row))[0]
        if len(idx) == 0:
            continue
        for k in idx:
            last = nodes[k]
            rest = ~mask & (size - 1)
            # expand: add node j
            jj = 0
            r = rest
            while r:
                b = r & -r
                j = b.bit_length() - 1
                r ^= b
                nm = mask | b
                cand = row[k] + dp[last, nodes[j]]
                if cand < f[nm, j]:
                    f[nm, j] = cand
                    par[nm, j] = k
    full = size - 1
    best = INF
    bestk = -1
    for k in range(m):
        v = f[full, k] + dp[nodes[k], start]
        if v < best:
            best = v
            bestk = k
    # reconstruct
    tour = []
    mask = full
    k = bestk
    while k >= 0:
        tour.append(nodes[k])
        pk = par[mask, k]
        mask ^= 1 << k
        k = int(pk)
    tour.reverse()
    tour = [start] + tour
    return float(best), tour


def tour_cost(dp: np.ndarray, tour: list[int]) -> float:
    s = 0.0
    for a, b in zip(tour, tour[1:] + tour[:1]):
        s += dp[a, b]
    return float(s)


# ---------------------------------------------------------------------------
# distance matrix
# ---------------------------------------------------------------------------

def dist_matrix(inst, n: int | None = None) -> np.ndarray:
    n = n or inst.n
    xy = inst.coords[:n].astype(np.float64)
    d = np.hypot(xy[:, None, 0] - xy[None, :, 0], xy[:, None, 1] - xy[None, :, 1])
    if inst.dist_type == "EUC_2D":
        D = np.rint(d)
    elif inst.dist_type == "CEIL_2D":
        D = np.ceil(d)
    elif inst.dist_type == "ATT":
        r = np.sqrt(d * d / 10.0)
        t = np.rint(r)
        D = t + (t < r)
    else:
        raise ValueError(inst.dist_type)
    np.fill_diagonal(D, np.inf)
    return D


def random_euclidean(n: int, seed: int, side: int = 1000) -> np.ndarray:
    rng = np.random.default_rng(seed)
    xy = rng.integers(0, side, size=(n, 2)).astype(np.float64)
    d = np.hypot(xy[:, None, 0] - xy[None, :, 0], xy[:, None, 1] - xy[None, :, 1])
    D = np.rint(d)
    np.fill_diagonal(D, np.inf)
    return D


# ---------------------------------------------------------------------------
# minimum 1-tree (classic Held-Karp form, fixed special node)
# ---------------------------------------------------------------------------

def mst_prim(D: np.ndarray, root: int = 0):
    """Prim MST on all nodes, rooted at `root`. Returns (cost, dad, deg)."""
    n = len(D)
    INF = np.inf
    in_tree = np.zeros(n, dtype=bool)
    in_tree[root] = True
    best = D[root].copy()
    best[root] = INF
    dad = np.full(n, root, dtype=np.int64)
    deg = np.zeros(n, dtype=np.int64)
    cost = 0.0
    for _ in range(n - 1):
        cand = np.where(in_tree, INF, best)
        j = int(np.argmin(cand))
        if not np.isfinite(cand[j]):
            raise ValueError("graph disconnected")
        cost += cand[j]
        in_tree[j] = True
        deg[j] += 1
        deg[int(dad[j])] += 1
        upd = (~in_tree) & (D[j] < best)
        best[upd] = D[j][upd]
        dad[upd] = j
    return cost, dad, deg


def min_one_tree_classic(D: np.ndarray, root: int = 0):
    """Held-Karp min 1-tree with special node `root`:
    MST on V\\{root} + two cheapest edges at root.
    Returns (cost, dad over V\\{root}, root_edges sorted)."""
    n = len(D)
    idx = [i for i in range(n) if i != root]
    sub = D[np.ix_(idx, idx)]
    # MST on sub graph, rooted at idx[0]
    m = len(idx)
    INF = np.inf
    in_tree = np.zeros(m, dtype=bool)
    in_tree[0] = True
    best = sub[0].copy()
    best[0] = INF
    dad_local = np.zeros(m, dtype=np.int64)
    cost = 0.0
    for _ in range(m - 1):
        cand = np.where(in_tree, INF, best)
        j = int(np.argmin(cand))
        cost += cand[j]
        in_tree[j] = True
        upd = (~in_tree) & (sub[j] < best)
        best[upd] = sub[j][upd]
        dad_local[upd] = j
    dad = np.full(n, -1, dtype=np.int64)
    for local_i, global_i in enumerate(idx):
        if local_i > 0:
            dad[global_i] = idx[dad_local[local_i]]
    root_edges = np.argsort(D[root, idx])[:2]
    root_edges = sorted(((float(D[root, idx[k]]), idx[k]) for k in root_edges))
    cost += root_edges[0][0] + root_edges[1][0]
    return cost, dad, root_edges


def min_one_tree_lkh_style(D: np.ndarray):
    """Reproduce LKH-3 Minimum1TreeCost: MST over all nodes, then for each leaf
    pick the cheapest edge to a non-tree-adjacent node, and add the edge of the
    leaf with the MAXIMUM such cheapest-edge cost.
    Returns (cost, extra_edge, leaf)."""
    cost, dad, deg = mst_prim(D)
    n = len(D)
    leaves = [i for i in range(n) if deg[i] == 1]
    best_extra = -1.0
    chosen = None
    for leaf in leaves:
        cand = D[leaf].copy()
        cand[leaf] = np.inf
        # skip tree-adjacent nodes: dad and children
        cand[dad[leaf]] = np.inf
        for i in range(n):
            if dad[i] == leaf:
                cand[i] = np.inf
        j = int(np.argmin(cand))
        if np.isfinite(cand[j]) and cand[j] > best_extra:
            best_extra = cand[j]
            chosen = (leaf, j)
    return cost + best_extra, chosen, None


def brute_force_min_one_tree(D: np.ndarray, root: int | None = 0):
    """Exhaustive (n<=8) min 1-tree. If root is None: tree+one-extra-edge family.
    If root given: standard Held-Karp family (tree on V\\{root} + 2 edges at root)."""
    n = len(D)
    best = np.inf
    best_obj = None
    # enumerate spanning trees via Prufer sequences on all n nodes
    for seq in itertools.product(range(n), repeat=max(n - 2, 0)):
        # decode
        deg = np.ones(n, dtype=int)
        for s in seq:
            deg[s] += 1
        edges = []
        seq2 = list(seq)
        for s in seq2:
            leaf = next(i for i in range(n) if deg[i] == 1)
            edges.append((leaf, s))
            deg[leaf] -= 1
            deg[s] -= 1
        rem = [i for i in range(n) if deg[i] == 1]
        if len(rem) == 2:
            edges.append((rem[0], rem[1]))
        elif len(rem) == 1 and n == 1:
            pass
        tree = set(tuple(sorted(e)) for e in edges)
        tcost = sum(D[a, b] for a, b in tree)
        if root is None:
            # add one extra edge not in tree
            for a in range(n):
                for b in range(a + 1, n):
                    if (a, b) not in tree:
                        v = tcost + D[a, b]
                        if v < best:
                            best = v
                            best_obj = (tree, (a, b))
        else:
            # tree must be spanning tree on V\{root}; standard HK = MST(V\root)+2 at root
            pass
    if root is None:
        return best, best_obj
    # standard HK via non-tree formula: min over tree(V\root)
    idx = [i for i in range(n) if i != root]
    m = len(idx)
    best = np.inf
    for seq in itertools.product(range(m), repeat=max(m - 2, 0)):
        deg = np.ones(m, dtype=int)
        for s in seq:
            deg[s] += 1
        edges = []
        for s in list(seq):
            leaf = next(i for i in range(m) if deg[i] == 1)
            edges.append((leaf, s))
            deg[leaf] -= 1
            deg[s] -= 1
        rem = [i for i in range(m) if deg[i] == 1]
        if len(rem) == 2:
            edges.append((rem[0], rem[1]))
        tcost = sum(D[idx[a], idx[b]] for a, b in edges)
        at_root = sorted(D[root, idx])
        v = tcost + at_root[0] + at_root[1]
        if v < best:
            best = v
    return best, None


if __name__ == "__main__":
    # sanity: classic min 1-tree vs LKH's implementation and brute force
    for n in (5, 6, 7):
        for seed in range(3):
            D = random_euclidean(n, seed)
            vc, _, _ = min_one_tree_classic(D, 0)
            vl, ch, _ = min_one_tree_lkh_style(D)
            vb, _ = brute_force_min_one_tree(D, root=0)
            print(f"n={n} seed={seed}: classic={vc:.0f} brute={vb:.0f} lkh_style={vl:.0f} ({ch})")
