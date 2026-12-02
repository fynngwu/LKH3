"""Exact chosen-root minimum 1-tree and textbook alpha (L-ME-003), scalar, int64.

Reference implementation used to *certify* the vectorised fast path
(`fast_alpha.chosen_root_alpha`).  Slow on purpose: one node at a time, plain
Python loops, explicit min() semantics, no sentinels.  Validated against brute
force enumeration of all rooted 1-trees in `selftest.py`.

Conventions (D-ME-001 with the L-ME-003 reading of LKH):
  * r^pi(i,j) = c_ij + pi_i + pi_j                       (integer, exact)
  * MST S of the FULL K_n under r^pi (Prim, ties -> smallest index)
  * admissible roots v: degree 1 in S; q_v = min_{x: (v,x) not in S} r^pi(v,x)
  * chosen root: argmax q_v (ties -> smallest id);     L_v(pi) = w(S) + q_v - 2*sum pi
  * alpha(v,x) = 0 if x == Dad_S(v) else r^pi(v,x) - q_v
  * alpha(i,j) = r^pi(i,j) - max_{f in path_S(i,j)} r^pi(f)   (i, j != v)
"""
from __future__ import annotations

import numpy as np


def prim_full(D: np.ndarray, pi: np.ndarray):
    n = D.shape[0]
    INF = 1 << 62
    in_tree = [False] * n
    best = [INF] * n
    dad = [-1] * n
    best[0] = 0
    total = 0
    for _ in range(n):
        u = -1
        bu = INF
        for v in range(n):
            if not in_tree[v] and best[v] < bu:
                bu = best[v]
                u = v
        if u < 0:
            raise RuntimeError("disconnected")
        in_tree[u] = True
        total += bu
        for v in range(n):
            if in_tree[v]:
                continue
            w = int(D[u, v]) + int(pi[u]) + int(pi[v])
            if w < best[v]:
                best[v] = w
                dad[v] = u
    return total, dad


def chosen_root(D, pi):
    n = D.shape[0]
    total, dad = prim_full(D, pi)
    deg = [0] * n
    tree = set()
    for v in range(n):
        if dad[v] >= 0:
            deg[v] += 1
            deg[dad[v]] += 1
            tree.add((min(v, dad[v]), max(v, dad[v])))
    best_v, best_q, best_x = -1, None, -1
    for v in range(n):
        if deg[v] != 1:
            continue
        q = None
        x_best = -1
        for x in range(n):
            if x == v:
                continue
            if (min(v, x), max(v, x)) in tree:
                continue
            w = int(D[v, x]) + int(pi[v]) + int(pi[x])
            if q is None or w < q:
                q = w
                x_best = x
        if best_q is None or q > best_q:
            best_v, best_q, best_x = v, q, x_best
    bound = total + best_q - 2 * int(pi.sum())
    return {"W": total, "dad": dad, "root": best_v, "q": best_q, "x": best_x,
            "bound": bound, "deg": deg, "tree": tree}


def alpha_all(D, pi, ot=None):
    n = D.shape[0]
    if ot is None:
        ot = chosen_root(D, pi)
    v = ot["root"]
    dad = ot["dad"]
    W = np.asarray(D, dtype=np.int64) + np.asarray(pi, np.int64)[:, None] + \
        np.asarray(pi, np.int64)[None, :]
    # adjacency of the full MST
    adj = [[] for _ in range(n)]
    for x in range(n):
        if dad[x] >= 0 and x != v:          # cut the leaf's parent edge
            adj[x].append((dad[x], int(W[x, dad[x]])))
            adj[dad[x]].append((x, int(W[x, dad[x]])))
    alpha = np.zeros((n, n), dtype=np.int64)
    for i in range(n):
        if i == v:
            continue
        # BFS from i, carrying the running max
        par = {i: (None, -1 << 62)}
        stack = [i]
        while stack:
            x = stack.pop()
            for (y, w) in adj[x]:
                if y in par:
                    continue
                pm = max(par[x][1], w)
                par[y] = (x, pm)
                stack.append(y)
                alpha[i, y] = int(W[i, y]) - pm
                alpha[y, i] = int(W[i, y]) - pm
    for x in range(n):
        if x == v:
            continue
        val = 0 if x == dad[v] else int(W[v, x]) - int(ot["q"])
        alpha[v, x] = val
        alpha[x, v] = val
    return alpha
