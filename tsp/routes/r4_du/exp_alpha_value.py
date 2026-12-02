"""P1 — how much of alpha does LKH's candidate rule actually observe?

LKH's `GenerateCandidates` (ConfigureCandidates.c:72-141) keeps, per node, the
`MaxCandidates` pairs with the smallest alpha among those with
`alpha <= MaxAlpha` (plus the node's Dad edge).  An ordering difference at rank
k+1 is therefore invisible.  Before asking "which proxy reproduces alpha?", we
must know how much of the ranking is used *and* whether the inserted entries are
genuinely the top-k (the strict-cutoff heuristic can skip entries).

For each node we report, from LKH's own dumped alpha table:
  * k_used      : number of entries LKH would insert (alpha <= MaxAlpha, not last)
  * k_truth     : rank-k_th entry value vs the k_th smallest alpha overall,
                  split into (i) `a > MaxAlpha` entries and (ii) `cutoff` entries
                  (a <= MaxAlpha but dropped by the (a, d) >= worst test)
  * slackness   : how many entries with a < max(a_topk) LKH failed to insert,
                  and how far above a_topk such an entry sits.
Run: .venv/bin/python tsp/routes/r4_du/exp_alpha_value.py --instances eil51 ...
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tsp" / "routes" / "r4_du"))
import dual_core as dc  # noqa: E402

DATA = ROOT / "tsp" / "routes" / "r4_du" / "data"


def read_dump(path: Path):
    head = {}
    ids = []
    N = {}
    A = []
    for line in open(path):
        t = line.split()
        if not t:
            continue
        if t[0] == "#" and "BASE" in line:
            for kv in t[2:]:
                if "=" in kv:
                    k, v = kv.split("=", 1)
                    head[k] = v
        elif t[0] == "N":
            ids.append(int(t[1]))
            N[int(t[1])] = (int(t[2]), int(t[3]), int(t[4]))
        elif t[0] == "A":
            A.append((int(t[1]), int(t[2]), int(t[3]), int(t[4])))
    return head, np.array(ids), N, np.array(A, dtype=np.int64)


def analyse(inst: str, k: int, dump: Path):
    head, ids, N, A = read_dump(dump)
    n = len(ids)
    pos = {v: i for i, v in enumerate(ids)}
    maxalpha = int(head["MaxAlpha"])
    dad = np.full(n, -1, dtype=np.int64)
    cost = np.zeros(n, dtype=np.int64)
    for v, (d, c, p) in N.items():
        dad[pos[v]] = pos[d] - 1 if int(d) > 0 else -1
        cost[pos[v]] = c
    # adjacency: rows of A
    rows = {}
    for a, b, d, al in A:
        rows.setdefault(pos[a], []).append((pos[b], int(d), int(al)))
    stats = []
    for i in range(n):
        lst = rows.get(i, [])
        if not lst:
            continue
        al = np.array([t[2] for t in lst])
        order = np.argsort(al, kind="stable")
        kth_true = int(np.partition(al, min(k, len(al) - 1))[min(k, len(al) - 1)])
        # LKH's own criteria, exact reproduction of the insertion test
        cnt_mx = int((al > maxalpha).sum())
        # cutoff test is sequential; emulate it
        cand = []
        ncut = 0
        for (to, d, a) in lst:
            if a > maxalpha:
                continue
            if len(cand) == k and (a > cand[-1][2] or (a == cand[-1][2] and d >= cand[-1][1])):
                ncut += 1
                continue
            cand.append((to, d, a))
            cand.sort(key=lambda t: (t[2], t[1], t[0]))
        k_used = len(cand)
        top_alpha = cand[:k]
        a_top = max((c[2] for c in top_alpha), default=None)
        # entries that are strictly better than the worst inserted but not inserted
        missed = [(t, cnt) for t, cnt in [((to, d, a), None) for (to, d, a) in lst]
                  if a_top is not None and a < a_top and not any(t[0] == c[0] for c in cand)]
        stats.append({
            "node": int(ids[i]), "deg": len(lst), "k_used": k_used,
            "below_maxalpha": len(lst) - cnt_mx, "n_cutoff_dropped": ncut,
            "kth_true_alpha": kth_true, "kth_inserted_alpha": int(a_top) if a_top is not None else None,
            "n_missed_better": len(missed),
        })
    s = {key: np.array([x[key] for x in stats if x[key] is not None]) for key in
         ("deg", "k_used", "below_maxalpha", "n_cutoff_dropped", "kth_true_alpha",
          "kth_inserted_alpha", "n_missed_better")}
    out = {
        "instance": inst, "n": n, "k": k, "MaxAlpha": maxalpha,
        "sum_nnz": int(len(A)),
        "frac_pairs_within_maxalpha": float(len(A)) / (n * (n - 1)),
        "k_used_median": float(np.median(s["k_used"])),
        "k_used_min": int(s["k_used"].min()),
        "frac_nodes_full_k": float((s["k_used"] == k).mean()),
        "n_cutoff_dropped_total": int(s["n_cutoff_dropped"].sum()),
        "n_missed_better_total": int(s["n_missed_better"].sum()),
        "nodes_with_missed": int((s["n_missed_better"] > 0).sum()),
        "median_kth_true_alpha": float(np.median(s["kth_true_alpha"])),
        "median_kth_inserted_alpha": float(np.median(s["kth_inserted_alpha"])),
    }
    return out, stats


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--instances", nargs="+", default=["eil51", "pr1002"])
    ap.add_argument("--k", type=int, default=8)
    ap.add_argument("--dumps", default=str(DATA / "raw"))
    a = ap.parse_args(argv)
    res = []
    for inst in a.instances:
        dump = Path(a.dumps) / f"dump_{inst}_k{a.k}" / "alpha.txt"
        if not dump.exists():
            print(f"missing dump {dump}")
            continue
        out, stats = analyse(inst, a.k, dump)
        # per-node detail of the ALPHA-vs-QUADRANT question: top-k alpha values
        res.append(out)
        print(json.dumps(out))
    (DATA / f"alpha_value_k{a.k}.json").write_text(json.dumps(res, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
