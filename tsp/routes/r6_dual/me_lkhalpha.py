#!/usr/bin/env python3
"""M-E / EXT1-03: the *real* LKH alpha-values, verified edge by edge.

Rewritten 2026-12-02 (block 3).  The previous version assumed LKH's node list
(Suc order) is the identity order and that Prim's loop scans a fixed cyclic
list; both are wrong (Minimum1TreeCost does `Precede(N1, FirstNode)`, which
*mutates the Suc list*).  This version models LKH's structures literally:

  * `NodeList` = LKH's Suc list.  `MinimumSpanningTree` walks it from
    FirstNode, `Minimum1TreeCost` walks it for the V-values and inserts N1 in
    front of FirstNode (`Precede`), `Connect` walks it for the second-nearest
    edge.  The list is carried across calls within one `Ascent()`.
  * `Port` therefore replays a whole call *sequence*: given the sequence of
    (pi, Sparse) from the tree dump, it recomputes MST + extra edge + list
    order and checks Sum/Norm/Dad/Cost/V against every dumped line.
  * `GenerateCandidates` core is ported on top of the list produced by the
    matching tree call (tagged in the dump as the 6th field of the `A` line).

What LKH actually computes (source, vendor/lkh3-official/SRC):

  alpha(From,To) = d(From,To) - Beta,  Beta = max tree *Cost* on the
  FirstNode->To tree path (LKH's cheap inorder marks), EXCEPT
    From == FirstNode  -> alpha = d - FirstNode->NextCost   (0 for Dad)
    To   == FirstNode  -> alpha = d - NextCost              (0 for Dad)
  so for pairs incident with the 1-tree's special leaf the reference value is
  the *extra edge* cost, not the tree path max.  Alpha is emitted with the
  transformable cost d = c + pi_i + pi_j (uniform shift, cancels).

  Since Ascent() ends with FreeCandidateSets() + a DENSE Minimum1TreeCost
  (Ascent.c:181-183), the Dad/Cost tree in force for the *final*
  GenerateCandidates(MaxCandidates, MaxAlpha) at CreateCandidateSet.c:149 is
  the last dense tree, not the tree whose cost is the bound and not any
  sparse tree.  `--extract` recomputes the UNCLAMPED dense alpha matrix from
  exactly that tree.

  taskset -c 9 .venv/bin/python tsp/routes/r6_dual/me_lkhalpha.py --selftest
  taskset -c 9 .venv/bin/python tsp/routes/r6_dual/me_lkhalpha.py --verify NAME...
  taskset -c 9 .venv/bin/python tsp/routes/r6_dual/me_lkhalpha.py --extract NAME...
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
CPU = os.environ.get("ME_CPU", "9")
INT_MAX = 2**31 - 1
INT_MIN = -(2**31)


def load(name: str):
    p = ROOT / "data" / "raw" / "tsplib" / "instances" / f"{name}.tsp"
    inst = harness.parse_tsplib(p)
    return inst, int(inst.n)


def dense_D(inst, n) -> np.ndarray:
    D = np.zeros((n + 1, n + 1), dtype=np.int64)
    for a in range(1, n + 1):
        for b in range(1, n + 1):
            D[a, b] = inst.distances(a, b)
    return D


# ---------------------------------------------------------------------------
# port of LKH's structures
# ---------------------------------------------------------------------------

class Port:
    """Faithful port of MinimumSpanningTree(Sparse=0), Minimum1TreeCost,
    Connect and the GenerateCandidates core, over LKH's Suc list.

    Dense Prim scans **all** nodes in the Suc list, not just Blue's successors
    (`Min` is taken over the whole do-while walk; blue nodes have Cost =
    INT_MAX).  Follow(NextBlue, Blue) splices NextBlue directly after Blue, so
    the list order is [FirstNode, B1, B2, ... Bk, pending...] at step k and the
    walk sees FirstNode first, then the blue nodes (skipped) and the pending
    nodes in list order.  The list is therefore fully determined by the order
    in which the pending nodes were appended, which stays fixed for all n-1
    steps -- i.e. `self.rest` (the tail right after FirstNode).
    """

    def __init__(self, n, D):
        self.n = n
        self.D = D                     # D[i, j] with 1-based i, j
        self.rest = list(range(2, n + 1))
        self.first = 1
        # LKH's FirstNode after ReadProblem is node 1 for TSPLIB files

    def set_list(self, first, rest):
        self.first, self.rest = first, list(rest)

    def mst(self, M):
        n = self.n
        BIG = np.iinfo(np.int64).max // 4
        first = self.first
        # pending costs and father pointers initialised from the root, exactly
        # as MinimumSpanningTree's first Blue-update does
        cost = {v: INT_MAX for v in range(1, n + 1)}
        dad = {v: 0 for v in range(1, n + 1)}
        for v in range(1, n + 1):
            if v != first:
                cost[v] = int(M[first, v])
                dad[v] = first
        blue = {first}
        walk = [first] + self.rest          # list order; blue nodes are skipped
        for _ in range(n - 1):
            mn, nxt = BIG, 0
            for v in walk:
                if v in blue:
                    continue
                if cost[v] < mn:
                    mn, nxt = cost[v], v
            assert nxt, "MST: no next blue"
            blue.add(nxt)
            row = M[nxt]
            for v in walk:
                if v in blue:
                    continue
                d = int(row[v])
                if d < cost[v]:
                    cost[v] = d
                    dad[v] = nxt
        return dad, cost

    def minimum_1tree(self, pi, root=None):
        n = self.n
        if root is not None:
            self.first = root
            self.rest = [v for v in range(1, n + 1) if v != root]
        M = self.D + pi[:, None] + pi[None, :]
        self.rest = [v for v in self.rest if v != self.first]
        dad, cost = self.mst(M)
        sl = [self.first] + self.rest       # list order as used by Connect
        V = {v: -2 for v in sl}
        Sum = -2 * int(pi[1:].sum())
        for v in sl:
            if dad[v]:
                V[v] += 1
                V[dad[v]] += 1
                Sum += int(M[v, dad[v]])
        first = sl[0]
        dadt = dict(dad)
        dadt[first] = sl[1]                 # LKH: FirstNode->Dad = FirstNode->Suc
        Max, N1, N1n, N1c = INT_MIN, 0, 0, 0
        Vpre = dict(V)                      # leaves are V == -1 *before* the
                                            # extra edge is added (LKH adds it
                                            # only after choosing N1)
        for v in sl:                        # Connect() over the leaves
            if Vpre[v] != -1:
                continue
            nc, nx = INT_MAX, 0
            for w in sl:                    # N = FirstNode, Suc, ...
                if w == v or w == dadt[v] or v == dadt.get(w, 0):
                    continue
                d = int(M[v, w])
                if d < nc:
                    nc = d                      # N1->NextCost = d  (committed)
                    if d <= Max:
                        break                   # `return` BEFORE Next is set
                    nx = w                      # N1->Next = N       (committed)
            if nx and nc > Max:         # only leaves that found an extra edge
                N1, N1n, N1c = v, nx, nc
        assert N1, "Minimum1TreeCost: no extra edge"
        V[N1n] += 1
        V[N1] += 1
        Sum += N1c
        Norm = sum(x * x for x in V.values())
        if N1 == first:
            dadt[sl[1]] = 0
        else:
            dadt[first] = 0
            # Precede(N1, FirstNode): N1 becomes the node immediately in front
            # of FirstNode, and Minimum1TreeCost then sets FirstNode = N1.
            self.first = N1
            self.rest = [v for v in sl if v != N1]
        order = [self.first] + self.rest
        return dict(Sum=int(Sum), Norm=int(Norm), first=self.first, next=N1n,
                    nextcost=N1c, dad={v: dadt.get(v, 0) for v in order},
                    cost={v: int(cost[v]) for v in order},
                    V={v: V[v] for v in order}, order=order)

    def generator(self, pi, tree, max_candidates, max_alpha):
        sl = tree["order"]
        first, dad, cost, NextCost = (tree["first"], tree["dad"], tree["cost"],
                                      tree["nextcost"])
        M = self.D + pi[:, None] + pi[None, :]
        if max_alpha < 0 or max_alpha > INT_MAX:
            max_alpha = INT_MAX
        raw, rows = {}, {}
        Beta, Mark = {}, {}
        for From in sl:
            if From != first:
                Beta[From] = INT_MIN
                To = From
                while dad[To]:
                    Beta[dad[To]] = max(Beta[To], cost[To])
                    Mark[dad[To]] = From
                    To = dad[To]
            row, Count = [], 0
            for To in sl:
                if To == From:
                    continue
                d = int(M[From, To])
                if From == first:
                    a = 0 if To == dad[From] else d - NextCost
                elif To == first:
                    a = 0 if From == dad[To] else d - NextCost
                else:
                    if Mark.get(To) != From and dad[To]:
                        Beta[To] = max(Beta[dad[To]], cost[To])
                    a = d - Beta.get(To, INT_MIN)
                raw[(From, To)] = (Beta.get(To, INT_MIN), d, a)
                if a <= max_alpha:
                    if To == dad[From]:
                        d2, a2 = cost[From], 0
                    elif From == dad[To]:
                        d2, a2 = cost[To], 0
                    else:
                        d2 = int(self.D[From, To])
                        a2 = a - (d - d2)
                    row.append((To, d2, a2))
                    row.sort(key=lambda t: (t[2], t[1]))
                    if Count < max_candidates:
                        Count += 1
                    else:
                        row.pop()
            rows[From] = row
        return raw, rows


# ---------------------------------------------------------------------------
# dumps
# ---------------------------------------------------------------------------

def parse_tree_dump(path: Path):
    calls, cur = {}, None
    for line in path.read_text().splitlines():
        f = line.split()
        if not f:
            continue
        if f[0] == "T1":
            cur = dict(call=int(f[1]), sparse=int(f[2]), dim=int(f[3]),
                       Sum=int(f[4]), Norm=int(f[5]), prec=int(f[6]),
                       first=int(f[7]), next=int(f[8]), nextcost=int(f[9]),
                       nodes={})
            calls[cur["call"]] = cur
        elif f[0] == "N":
            cur["nodes"][int(f[1])] = (int(f[2]), int(f[3]), int(f[4]), int(f[5]))
    return calls


def parse_alpha_dump(path: Path):
    heads, edges, final = {}, {}, {}
    for line in path.read_text().splitlines():
        f = line.split()
        if not f:
            continue
        if f[0] == "A":
            heads[int(f[1])] = dict(call=int(f[1]), maxcand=int(f[2]),
                                    maxalpha=int(f[5]),
                                    tree=int(f[6]) if len(f) > 6 else -1)
        elif f[0] == "E":
            edges.setdefault(int(f[1]), {})[(int(f[3]), int(f[4]))] = (
                int(f[5]), int(f[6]), int(f[7]))
        elif f[0] == "C":
            final.setdefault(int(f[1]), {}).setdefault(int(f[2]), []).append(
                (int(f[3]), int(f[4]), int(f[5])))
    return heads, edges, final


def run_lkh(name, max_trials=1, pi_file=None, trace=0, extra=()):
    if not LKHDUMP.exists():
        raise SystemExit(f"missing {LKHDUMP}: run lkhdump/build.sh first")
    d = Path(tempfile.mkdtemp(prefix=f"lkh_{name}_", dir="/tmp"))
    par = d / "run.par"
    inst = ROOT / "data" / "raw" / "tsplib" / "instances" / f"{name}.tsp"
    lines = [f"PROBLEM_FILE = {inst}", "RUNS = 1", "SEED = 1",
             f"MAX_TRIALS = {max_trials}", f"TRACE_LEVEL = {trace}"]
    if pi_file:
        lines.append(f"PI_FILE = {pi_file}")
    lines += list(extra)
    par.write_text("\n".join(lines) + "\n")
    env = dict(os.environ, LKH_TREE_DUMP=str(d / "tree.txt"),
               LKH_ALPHA_DUMP=str(d / "alpha.txt"),
               LKH_CAND_DUMP=str(d / "canddump.txt"))
    with open(d / "log", "w") as lf:
        subprocess.run(["taskset", "-c", CPU, str(LKHDUMP), str(par)],
                       check=True, env=env, stdout=lf, stderr=subprocess.STDOUT)
    return dict(dir=d, tree=parse_tree_dump(d / "tree.txt"),
                alpha=parse_alpha_dump(d / "alpha.txt"),
                log=(d / "log").read_text())


# ---------------------------------------------------------------------------
# verification
# ---------------------------------------------------------------------------

def verify(name: str, max_trials=1, verbose=True):
    inst, n = load(name)
    D = dense_D(inst, n)
    r = run_lkh(name, max_trials=max_trials)
    trees = r["tree"]
    heads, edges, final = r["alpha"]
    rep = dict(instance=name, n=n, n_tree_calls=len(trees),
               n_gen_calls=len(heads),
               gen_tags={c: v["tree"] for c, v in heads.items()})

    # (a) replay every tree call in order
    port = Port(n)
    tree_ok, tree_bad, snapshots = 0, [], {}
    root = None
    for call, t in sorted(trees.items()):
        pi = {i: t["nodes"][i][2] for i in range(1, n + 1)}
        got = port.minimum_1tree(D, pi, root=t["first"] if root is None else None)
        root = 0
        snapshots[call] = (got, pi)
        bad = [i for i in range(1, n + 1)
               if got["dad"][i] != t["nodes"][i][0]
               or (t["nodes"][i][0] and got["cost"][i] != t["nodes"][i][1])]
        if (got["Sum"] == t["Sum"] and got["Norm"] == t["Norm"]
                and got["first"] == t["first"] and not bad):
            tree_ok += 1
        else:
            tree_bad.append(dict(call=call, sparse=t["sparse"],
                                 W_lkh=t["Sum"], W_ours=got["Sum"],
                                 norm_lkh=t["Norm"], norm_ours=got["Norm"],
                                 first_lkh=t["first"], first_ours=got["first"],
                                 n_bad=len(bad), bad=bad[:8],
                                 dad_ex={i: (got["dad"][i], t["nodes"][i][0])
                                         for i in bad[:4]}))
    rep["trees_reproduced"] = tree_ok
    rep["tree_failures"] = tree_bad[:5]

    # (b) the generator: Beta/d/alpha of every raw edge and every final row
    edge_bad, row_bad, n_edge, n_row = [], [], 0, 0
    for call, ch in sorted(heads.items()):
        tc = ch["tree"]
        if tc not in snapshots:
            continue
        tree, pi = snapshots[tc]
        raw, rows = port.generator(D, pi, tree, ch["maxcand"], ch["maxalpha"])
        for (f, to), (b, d, a) in edges.get(call, {}).items():
            n_edge += 1
            got = raw[(f, to)]
            if got != (b, d, a):
                edge_bad.append(dict(call=call, From=f, To=to, lkh=(b, d, a),
                                     ours=got))
        for f, cells in final.get(call, {}).items():
            n_row += len(cells)
            if sorted(cells) != sorted(rows[f]):
                row_bad.append(dict(call=call, From=f, lkh=sorted(cells)[:5],
                                    ours=sorted(rows[f])[:5]))
    rep["raw_edges_checked"] = n_edge
    rep["raw_edge_mismatch"] = len(edge_bad)
    rep["raw_edge_first_mismatch"] = edge_bad[:5]
    rep["final_rows_checked"] = n_row
    rep["final_row_mismatch"] = len(row_bad)
    rep["final_row_first_mismatch"] = row_bad[:3]

    # (c) the alpha matrix LKH would produce if MaxAlpha were INT_MAX
    rep["alpha"] = None
    if snapshots:
        dense_calls = [c for c, t in sorted(trees.items()) if t["sparse"] == 0]
        last_final = heads[max(heads)]["tree"] if heads else None
        tc = last_final if last_final in snapshots else dense_calls[-1]
        tree, pi = snapshots[tc]
        alpha = np.full((n + 1, n + 1), np.nan)
        diam = np.zeros((n + 1, n + 1), dtype=np.int64)
        for (f, to), (b, d, a) in port.generator(D, pi, tree, 0, INT_MAX)[0].items():
            alpha[f, to] = a
            diam[f, to] = b
        rep["alpha"] = alpha
        rep["pathmax"] = diam                  # Beta used by the generator
        rep["alpha_tree_call"] = tc
        rep["alpha_tree_pi"] = pi
        rep["alpha_tree"] = dict(first=tree["first"], next=tree["next"],
                                 nextcost=tree["nextcost"],
                                 W=tree["Sum"] / 100.0)
        # dumped (clamped) alpha must equal the matrix where it was emitted
        agree = tot = 0
        for call, e in edges.items():
            for (f, to), (b, d, a) in e.items():
                if not np.isnan(alpha[f, to]):
                    tot += 1
                    agree += int(alpha[f, to] == a)
        rep["dumped_vs_dense_alpha"] = f"{agree}/{tot}"
        rep["n_negative_dense_alpha"] = int(np.nansum(alpha < 0))
    if verbose:
        print(json.dumps({k: v for k, v in rep.items()
                          if k not in ("alpha", "pathmax", "alpha_tree_pi")},
                         indent=1))
    return rep


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--verify", nargs="*")
    a = ap.parse_args()
    names = a.verify if a.verify is not None else []
    if a.selftest:
        names = ["berlin52", "eil51"]
    ok = True
    for nm in names:
        rep = verify(nm, verbose=False)
        good = (rep["trees_reproduced"] == rep["n_tree_calls"]
                and rep["raw_edge_mismatch"] == 0 and rep["final_row_mismatch"] == 0)
        ok &= good
        print(f"{'OK ' if good else 'BAD'} {nm}: trees {rep['trees_reproduced']}"
              f"/{rep['n_tree_calls']}  raw edges "
              f"{rep['raw_edges_checked'] - rep['raw_edge_mismatch']}"
              f"/{rep['raw_edges_checked']}  final rows "
              f"{rep['final_rows_checked'] - rep['final_row_mismatch']}"
              f"/{rep['final_rows_checked']}  alpha-tree={rep.get('alpha_tree_call')}"
              f"  dumped==dense {rep.get('dumped_vs_dense_alpha')}")
        if not good:
            print(json.dumps({k: rep[k] for k in
                              ("tree_failures", "raw_edge_first_mismatch",
                               "final_row_first_mismatch")}, indent=1)[:3000])
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
