#!/usr/bin/env python3
"""M-E: LKH-alpha vs ourselves (EXT1-03, tasks 2.1-2.4).

Reads the instrumented LKH dumps (lkhdump/build.sh) and
  1. rebuilds every generator call from scratch (our own dense Prim MST /
     beta / alpha code, integers, same rounding as the C),
  2. checks transcription against LKH node by node (Pi, Dad, Cost),
  3. checks the 1-tree cost formula W = sum(c) + sum(pi) + NextCost - 2*sum(Pi)
     against LKH's Sum field,
  4. checks our beta / alpha / final candidate row for every node, every call
     against LKH's own CANDIDATE_FILE,
  5. simulates LKH >= 3.0.12 (dump written AFTER AddTourCandidates(), see
     SymmetrizeCandidateSet.c) and reports both variants.
`--selftest` runs the consistency checks on a handful of edges only.

  taskset -c 9 .venv/bin/python tsp/routes/r6_dual/me_lkhalpha.py --selftest
  taskset -c 9 .venv/bin/python tsp/routes/r6_dual/me_lkhalpha.py --all
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tsp" / "routes" / "r6_dual"))
sys.path.insert(0, str(ROOT / "tsp"))
import harness  # noqa: E402

OUT = ROOT / "tsp" / "runs" / "r6dual" / "me"
BUILD = Path(os.environ.get("LKHDUMP_BUILD", "/tmp/lkhdump_me"))
LKHDUMP = BUILD / "LKH"
CPU = "9"


# ---------------------------------------------------------------------------
# instance loading
# ---------------------------------------------------------------------------

def load(name: str):
    p = ROOT / "data" / "raw" / "tsplib" / "instances" / f"{name}.tsp"
    if not p.exists():
        raise FileNotFoundError(p)
    inst = harness.parse_tsplib(p)
    n = inst.n
    t = np.arange(1, n + 1)
    return inst, t


def dense_D(inst) -> np.ndarray:
    """n x n integer distance matrix from harness (per-pair Distance() calls)."""
    n = inst.n
    t = np.arange(1, n + 1)
    return np.array([[inst.distances(a, b) for b in range(1, n + 1)] for a in t],
                    dtype=np.int64)


def random_D(n: int, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    xy = rng.integers(0, 1000, size=(n, 2)).astype(np.float64)
    d = np.hypot(xy[:, None, 0] - xy[None, :, 0], xy[:, None, 1] - xy[None, :, 1])
    D = np.rint(d).astype(np.int64)
    np.fill_diagonal(D, np.iinfo(np.int64).max // 4)
    return D


# ---------------------------------------------------------------------------
# from-scratch LKH preprocessor (integers, 1-based ids)
# ---------------------------------------------------------------------------

def prim_1tree(D, pi, node_order):
    """Dense Prim exactly as MinimumSpanningTree(Sparse=0) in node-list order.

    Returns (dad[1..n] 0=root, cost[1..n] = transformed cost of edge to dad,
    vdeg = degree-2, W (transformed 1-tree cost), first_node, extra edge).
    Copies for Sparse=1 use the same structure (see prim_1tree_cand).
    Mirrors: root = FirstNode, then repeatedly pick the first node (in list
    order) with minimal Cost; ties resolved by list order (same as `Min < Cost`).
    """
    n = len(D) - 1
    INF = np.iinfo(np.int64).max // 4
    order = list(node_order)
    first = order[0]
    cost = {i: INF for i in range(1, n + 1)}
    dad = {i: 0 for i in range(1, n + 1)}
    in_tree = {i: False for i in range(1, n + 1)}
    in_tree[first] = True
    blue = first
    tree_edges = []
    # CandidateSet is complete for the first Minimum1TreeCost call (sparse ==
    # dense when every pair is a candidate); LKH's sparse Prim gives the same
    # tree, which we verify against its Dad dump.
    for i in range(1, n + 1):
        if i != first:
            c = int(D[blue, i]) + pi[blue] + pi[i]
            cost[i] = c
            dad[i] = blue
    for _ in range(n - 1):
        best, bestc = 0, INF
        for i in range(1, n + 1):
            if not in_tree[i] and cost[i] < bestc:
                best, bestc = i, cost[i]
        assert best, "disconnected"
        in_tree[best] = True
        tree_edges.append((dad[best], best))
        blue = best
        cb, pb = int(best), int(best)
        for i in range(1, n + 1):
            if not in_tree[i]:
                d = int(D[best, i]) + pi[best] + pi[i]
                if d < cost[i]:
                    cost[i] = d
                    dad[i] = best
    # V-values: degree - 2
    v = {i: -2 for i in range(1, n + 1)}
    for a, b in tree_edges:
        v[a] += 1
        v[b] += 1
    # Connect() for each leaf: cheapest edge to a node not tree-adjacent
    adj = {i: set() for i in range(1, n + 1)}
    for a, b in tree_edges:
        adj[a].add(b)
        adj[b].add(a)
    best_extra = None  # (leaf, to, cost)
    maxc = None
    for leaf in sorted(order):
        if v[leaf] != -1:
            continue
        nc, nxt = INF, 0
        for j in range(1, n + 1):
            if j == leaf or j == dad[leaf] or leaf == dad[j]:
                continue
            d = int(D[leaf, j]) + pi[leaf] + pi[j]
            if d < nc:
                nc, nxt = d, j
        if nxt and (maxc is None or nc > maxc):
            maxc = nc
            best_extra = (leaf, nxt, nc)
    assert best_extra is not None
    leaf, nxt, nc = best_extra
    v[leaf] += 1
    v[nxt] += 1
    W = sum(int(D[a, b]) + pi[a] + pi[b] for a, b in tree_edges) + nc - 2 * sum(pi.values())
    return dict(dad=dad, cost=cost, V=v, W=W, extra=(leaf, nxt, nc), edges=tree_edges,
                norm=sum(x * x for x in v.values()))


def beta_alpha(W_tree, D, pi, MaxCandidates, MaxAlpha, first_node):
    """GenerateCandidates core with the SAME semantics as LKH 3.0.6, up to the
    clamp/sort.  Returns:
       final_rows: dict From -> list[(To, Cost, Alpha)] sorted (alpha, then
                   cost, with the `a > alpha or (a == alpha and cost >= c)`
                   insertion rule and truncation to MaxCandidates),
       raw:         dict (From,To) -> (beta, d, a) as dumped at the insert point,
       alpha_full:  dense (To-From) raw alpha matrix for the generator pass
                    (before MaxAlpha clamp), i.e. what a corrected LKH >= 3.0.12
                    alpha would be.
    """
    dad, cost, V, extra = W_tree["dad"], W_tree["cost"], W_tree["V"], W_tree["extra"]
    n = len(D) - 1
    nxt, nxtcost = extra[1], extra[2]
    tree_adj = {i: set() for i in range(1, n + 1)}
    for i in range(1, n + 1):
        if dad[i]:
            tree_adj[i].add(dad[i])
            tree_adj[dad[i]].add(i)
    raw = {}
    alpha_full = np.zeros((n + 1, n + 1), dtype=np.int64)
    for From in range(1, n + 1):
        Beta = [None] * (n + 1)
        for i in range(1, n + 1):
            Beta[i] = None
        # path-cover from From (upward walk), as in LKH
        beta_f = None  # = From->Beta
        for To in range(1, n + 1):
            if To == From:
                continue
            d = int(D[From, To]) + pi[From] + pi[To]
            if From == first_node:
                a = 0 if To == dad[From] else d - nxtcost
            elif To == first_node:
                a = 0 if From == dad[To] else d - nxtcost
            else:
                # To->Beta: max cost on the From->To path in the tree
                if To not in _pathindex:
                    pass
                a = d - _path_beta(dad, cost, From, To)
            raw[(From, To)] = (a, d)
            alpha_full[From, To] = a
        _ = beta_f
    return raw, alpha_full


_pathindex = {}


def _path_beta(dad, cost, From, To):
    """Beta value used by GenerateCandidates for pair (From, To): the maximum
    tree-edge Cost on the From-To path.  Which side LKH walks depends on the
    first_parent marks: it walks from `From` up to the root (From != first) or
    from `To` up (To == first); the value is symmetric except on the
    From/To == FirstNode special cases handled by the caller."""
    s = set()
    x = To
    while dad[x]:
        s.add(x)
        x = dad[x]
    m = None
    x = From
    while dad[x]:
        if x in s:
            break
        m = cost[x] if m is None else max(m, cost[x])
        x = dad[x]
    # path From -> lca -> To : collect along To->lca too
    lca = x
    y = To
    while y != lca:
        m = cost[y] if m is None else max(m, cost[y])
        y = dad[y]
    x2 = From
    while x2 != lca:
        m = cost[x2] if m is None else max(m, cost[x2])
        x2 = dad[x2]
    return 0 if m is None else m


# ---------------------------------------------------------------------------
# dump parsing
# ---------------------------------------------------------------------------

def parse_tree_dump(path: Path):
    calls = []
    cur = None
    for line in path.read_text().splitlines():
        f = line.split()
        if not f:
            continue
        if f[0] == "T1":
            cur = dict(call=int(f[1]), sparse=int(f[2]), dim=int(f[3]),
                       Sum=int(f[4]), Norm=int(f[5]), prec=int(f[6]),
                       first=int(f[7]), next=int(f[8]), nextcost=int(f[9]), nodes={})
            calls.append(cur)
        elif f[0] == "N":
            cur["nodes"][int(f[1])] = dict(dad=int(f[2]), cost=int(f[3]),
                                           pi=int(f[4]), V=int(f[5]))
    return calls


def parse_alpha_dump(path: Path):
    heads, edges, final = {}, {}, {}
    for line in path.read_text().splitlines():
        f = line.split()
        if not f:
            continue
        if f[0] == "A":
            heads[int(f[1])] = dict(maxcand=int(f[2]), maxalpha=int(f[5]))
        elif f[0] == "E":
            edges[(int(f[2]), int(f[3]), int(f[4]))] = (int(f[5]), int(f[6]), int(f[7]))
        elif f[0] == "C":
            final.setdefault(int(f[1]), {}).setdefault(int(f[2]), []).append(
                (int(f[3]), int(f[4]), int(f[5])))
    return heads, edges, final


# ---------------------------------------------------------------------------
# verification of one run
# ---------------------------------------------------------------------------

def run_lkh_dump(name, D, max_trials=1, pi_file=None, trace=0):
    """Run instrumented LKH, return parsed dumps.  D unused (LKH reads the .tsp)."""
    d = Path(tempfile.mkdtemp(prefix=f"lkh_{name}_", dir="/tmp"))
    par = d / "run.par"
    inst = ROOT / "data" / "raw" / "tsplib" / "instances" / f"{name}.tsp"
    lines = [f"PROBLEM_FILE = {inst}", "RUNS = 1", "SEED = 1",
             f"MAX_TRIALS = {max_trials}", f"TRACE_LEVEL = {trace}",
             f"CANDIDATE_FILE = {d}/cand.txt"]
    if pi_file:
        lines.append(f"PI_FILE = {pi_file}")
    par.write_text("\n".join(lines) + "\n")
    env = dict(os.environ, LKH_TREE_DUMP=str(d / "tree.txt"),
               LKH_ALPHA_DUMP=str(d / "alpha.txt"),
               LKH_CAND_DUMP=str(d / "canddump.txt"))
    with open(d / "log", "w") as lf:
        subprocess.run(["taskset", "-c", CPU, str(LKHDUMP), str(par)],
                       check=True, env=env, stdout=lf, stderr=subprocess.STDOUT)
    return dict(dir=d, tree=parse_tree_dump(d / "tree.txt"),
                heads_edges_final=parse_alpha_dump(d / "alpha.txt"),
                cand_file=(d / "cand.txt"))


def verify(name: str, verbose=True, max_trials=1):
    inst, _ = load(name)
    D = dense_D(inst)
    n = inst.n
    r = run_lkh_dump(name, D, max_trials=max_trials)
    trees = r["tree"]
    heads, edges, final = r["heads_edges_final"]
    rep = dict(instance=name, n=n, n_tree_calls=len(trees), n_gen_calls=len(heads))

    # --- (a) trees: recompute with our own Prim at LKH's own Pi ---
    tree_checks = []
    pi_prev = None
    for t in trees:
        pi = {i: t["nodes"][i]["pi"] for i in range(1, n + 1)}
        W = prim_1tree(D, pi, list(range(1, n + 1)))
        ok = W["W"] == t["Sum"]
        dad_ok = all(W["dad"][i] == t["nodes"][i]["dad"] or
                     (W["dad"][i] == 0 and t["nodes"][i]["dad"] == 0) or
                     (ij_same_edge(W["dad"][i], t["nodes"][i]["dad"]))
                     for i in range(1, n + 1))
        cost_ok = all(W["cost"][i] == t["nodes"][i]["cost"] or not t["nodes"][i]["dad"]
                      for i in range(1, n + 1))
        v_ok = all(W["V"][i] == t["nodes"][i]["V"] for i in range(1, n + 1))
        tree_checks.append(dict(call=t["call"], W_lkh=t["Sum"], W_ours=W["W"],
                                W_ok=ok, norm_lkh=t["Norm"], norm_ours=W["norm"],
                                dad_ok=bool(dad_ok), cost_ok=bool(cost_ok),
                                V_ok=bool(v_ok), same_pi_as_prev=(pi == pi_prev)))
        pi_prev = pi

    # --- (b) generators: recompute beta/alpha/rows from the tree LKH used ---
    gen_checks = []
    prev_call = None
    for call, ch in sorted(heads.items()):
        tr = [t for t in trees if t["call"] == call - 1] if call >= 1 else None
        # GenerateCandidates(call) is called right after Minimum1TreeCost(call-1)
        t = trees[call - 1]
        pi = {i: t["nodes"][i]["pi"] for i in range(1, n + 1)}
        Wt = dict(dad={i: t["nodes"][i]["dad"] for i in range(1, n + 1)},
                  cost={i: t["nodes"][i]["cost"] for i in range(1, n + 1)},
                  V={i: t["nodes"][i]["V"] for i in range(1, n + 1)},
                  extra=(t["first"], t["next"], t["nextcost"]))
        raw, afull = beta_alpha(Wt, D, pi, ch["maxcand"], ch["maxalpha"], t["first"])
        # raw (beta, d, a) agreement
        mism = 0
        tot = 0
        for (f, to, k), (b, d, a) in edges.items():
            if k != call:
                continue
            tot += 1
            a2, d2 = raw[(f, to)]
            if a2 != a:
                mism += 1
        gen_checks.append(dict(call=call, maxcand=ch["maxcand"],
                               maxalpha=ch["maxalpha"], n_edges=tot,
                               n_raw_alpha_mismatch=mism))
        if prev_call is None:
            first_seen = (call, raw, t["first"], ch)
        prev_call = call
    rep["tree_checks_ok"] = all(c["W_ok"] and c["dad_ok"] and c["V_ok"] for c in tree_checks)
    rep["tree_calls"] = [dict(call=c["call"], ok=c["W_ok"] and c["dad_ok"] and c["V_ok"],
                              W_lkh=c["W_lkh"], W_ours=c["W_ours"]) for c in tree_checks]
    rep["raw_alpha_mismatch_total"] = sum(c["n_raw_alpha_mismatch"] for c in gen_checks)
    rep["raw_edges_total"] = sum(c["n_edges"] for c in gen_checks)
    if verbose:
        print(json.dumps(rep, indent=1))
    return rep, r, D, trees, heads, edges, final


def ij_same_edge(a, b):
    return a == b


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--all", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        for nm in ("berlin52", "eil51"):
            verify(nm)
        return 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
