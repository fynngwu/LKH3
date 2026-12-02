"""Admission metric for a candidate SET (RK route, Lead-prioritised mechanism).

For a per-node candidate budget k, a score admits the k lowest-scoring neighbours
of the node.  Tour edges have degree 2 at every node, so the number of tour edges
a node's candidate list can hold is between min(2, #tour edges that are
candidates at that node) and min(k, that count).  We therefore report

  admitted / ceiling_lo   (1.0 = every node holds all its tour edges)
  admitted / ceiling_hi   (1.0 = every node holds k tour edges if k are available)

against three orderings on the SAME row set: the learned score, LKH's own
(Alpha, Cost) proxy = rank_min (features exclude alpha; rank is the alpha-free
proxy and is LKH's primary NN-graph order), and random.

Ceilings use degree 2: a tour edge incident to a node counts once for that node.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rkbuild  # noqa: E402
import rktrain  # noqa: E402


def per_node_budget(r_rows, k):
    """Nodes present in the row set (edge_i is the lower endpoint)."""
    return r_rows


def admission(rows: dict, score: np.ndarray, k: int = 5):
    """rows: dict with edge_i, edge_j, y, rank, node.  score: 1 per row.

    Returns (admitted, ceiling_lo, ceiling_hi) summed over nodes.
    """
    ni = rows["node"].astype(np.int64)
    yv = rows["y"] == 1
    sc = np.asarray(score, dtype=np.float64)
    order = np.empty(len(sc), dtype=np.int64)
    # order rows inside each node by score
    for node in np.unique(ni).tolist():
        sel = np.flatnonzero(ni == node)
        order[sel] = sel[rktrain.order_desc(sc[sel])]
    # take the first k rows of every node (rows are contiguous per node)
    admitted = 0
    ceil_lo = 0
    ceil_hi = 0
    start = 0
    n = len(ni)
    while start < n:
        end = start
        while end < n and ni[end] == ni[start]:
            end += 1
        blk = order[start:end][:k]
        t = int(yv[blk].sum())
        tot_pos = int(yv[start:end].sum())
        admitted += t
        ceil_lo += min(2, tot_pos)
        ceil_hi += min(k, tot_pos)
        start = end
    return admitted, ceil_lo, ceil_hi


def to_nodes(ds_inst: dict):
    """Duplicate each row into the two endpoint blocks (edge appears in both
    endpoint candidate lists) and add a `node` column."""
    n = int(max(ds_inst["edge_i"].max(), ds_inst["edge_j"].max())) + 1
    keys = ["edge_i", "edge_j", "y", "rank"] + [k for k in ds_inst
                                                if k.startswith(("d_", "rank", "lens",
                                                                 "clock", "north", "angle",
                                                                 "knn", "ring", "eccen",
                                                                 "strad"))]
    keys = list(dict.fromkeys(keys))
    a = {k: np.asarray(ds_inst[k]) for k in keys}
    a["node"] = np.asarray(ds_inst["edge_i"], dtype=np.int64)
    b = {k: np.asarray(ds_inst[k]) for k in keys}
    b["node"] = np.asarray(ds_inst["edge_j"], dtype=np.int64)
    # swap edge endpoints so that for rows keyed on the other endpoint the
    # features are the same (features are symmetric by construction)
    out = {}
    for k in list(a) + ["node"]:
        out[k] = np.concatenate([a[k], b[k]])
    # sort by node so blocks are contiguous
    o = np.argsort(out["node"], kind="stable")
    for k in out:
        out[k] = out[k][o]
    return out, n


if __name__ == "__main__":
    ds = rkbuild.load_tag("g0", "dev")
    for nm in sorted(ds):
        rows, n = to_nodes(ds[nm])
        for k in (5, 10):
            a_s, lo, hi = admission(rows, rows["rank"].astype(float), k)
            rng = np.random.default_rng(0)
            a_r, _, _ = admission(rows, rng.normal(size=len(rows["rank"])), k)
            print(f"{nm:11s} k={k:2d}  rank-order {a_s:5d}/{lo:5d} (lo) {a_s/max(lo,1):.3f} "
                  f"| random {a_r:5d} ({a_r/max(lo,1):.3f}) ceiling_hi={hi}")
