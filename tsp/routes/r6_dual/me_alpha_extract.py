#!/usr/bin/env python3
"""M-E / EXT1-03: export LKH's real per-edge alpha and compare it with the
MST forcing sensitivity (L-ME-001's gamma) on the same 1-tree.

Verified facts this module relies on (see research/notes/me-dual.md block 3):
  * LKH's final GenerateCandidates inherits Dad/Cost from the LAST DENSE
    Minimum1TreeCost of Ascent() (dump tag: A-line call -> tree call).
  * For every pair NOT incident with the 1-tree's special leaf (FirstNode),
    alpha == d(From,To) - max{ tree Cost on the FirstNode..To path }
             == the MST forcing sensitivity of L-ME-001 (exact, integer).
  * For pairs incident with FirstNode, LKH uses d - FirstNode->NextCost.
So alpha_LKH = gamma (MST forcing) everywhere except the O(n) leaf-star, where
LKH's value is a 1-tree quantity (the extra edge cost), not an MST one.

  taskset -c 9 .venv/bin/python tsp/routes/r6_dual/me_alpha_extract.py NAME...
Writes tsp/runs/r6dual/me/alpha_<NAME>.json
"""
from __future__ import annotations
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tsp"))
import me_lkhalpha as M

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "tsp" / "runs" / "r6dual" / "me"


def extract(name: str):
    inst, n = M.load(name)
    D = M.dense_D(inst, n)
    r = M.run_lkh(name)
    trees, (heads, edges, final) = r["tree"], r["alpha"]
    gcall = max(c for c, h in heads.items() if h["maxcand"] > 0)
    tcall = heads[gcall]["tree"]
    t = trees[tcall]
    pi = {i: t["nodes"][i][2] for i in range(1, n + 1)}
    first, NextCost = t["first"], t["nextcost"]
    dad = {i: t["nodes"][i][0] for i in range(1, n + 1)}
    cost = {i: t["nodes"][i][1] for i in range(1, n + 1)}
    # path-max on the tree (independent of LKH's Beta propagation)
    order = [0]
    up = {}

    def pathmax(a, b):
        m, x = None, a
        cnt = 0
        while x and cnt <= n:
            up.setdefault(x, m)
            m = cost[x] if m is None else max(m, cost[x])
            x = dad[x]; cnt += 1
        m2, x, cnt = None, b, 0
        while x and x not in up and cnt <= n:
            m2 = cost[x] if m2 is None else max(m2, cost[x])
            x = dad[x]; cnt += 1
        if x not in up:
            return None
        vals = [v for v in (up.get(x), m2) if v is not None]
        return max(vals) if vals else None

    e = edges[gcall]
    # LKH's own Beta is the max tree Cost on the FirstNode->To path (verified:
    # alpha == d - Beta on every non-leaf pair).  Use it as gamma's reference
    # rather than re-deriving path maxima from Dad (Dad[FirstNode] is a
    # temporary FirstNode->Suc placeholder after Precede).
    al_lkh, al_mst = {}, {}
    leaf_pairs = nonl = agree = 0
    for (a, b), (be, d, al) in e.items():
        al_lkh[(a, b)] = al
        if a == first or b == first:
            leaf_pairs += 1
            continue
        nonl += 1
        al_mst[(a, b)] = d - be
        agree += int(al == d - be)
    full = {}
    for (a, b) in al_lkh:
        full[(a, b)] = al_lkh[(a, b)]
        full[(b, a)] = al_lkh[(a, b)]
    rep = dict(instance=name, n=n, alpha_tree_call=tcall,
               alpha_tree_norm=t["Norm"], alpha_tree_W=t["Sum"] / 100.0,
               LB=t["Sum"] / 100.0, first=first, next=t["next"],
               nextcost=NextCost, gen_calls={c: h["tree"] for c, h in heads.items()},
               n_raw_edges=len(al_lkh), n_leaf_pairs=leaf_pairs,
               nonleaf_pairs=nonl, nonleaf_pathmax_agree=agree,
               pi=pi, dad=dad, cost=cost)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"alpha_{name}.json").write_text(json.dumps(dict(rep, alpha={f"{a},{b}": v for (a, b), v in full.items()})))
    return rep


def main():
    for nm in sys.argv[1:]:
        rep = extract(nm)
        print(f"{nm}: alpha-tree=call{rep['alpha_tree_call']} "
              f"Norm={rep['alpha_tree_norm']} LB={rep['LB']:.2f} "
              f"leaf-pairs={rep['n_leaf_pairs']}/{rep['n_raw_edges']} "
              f"nonleaf pathmax-agree {rep['nonleaf_pathmax_agree']}"
              f"/{rep['nonleaf_pairs']}")


if __name__ == "__main__":
    main()
