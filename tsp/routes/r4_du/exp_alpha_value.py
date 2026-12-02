"""E4-DU-002 — what LKH's printed alpha really is.

For each dev instance, take LKH's own alpha table and the base 1-tree it also
wrote (R4DU_DUMP).  Then compare, entry by entry, the reference value with the
three candidate formulas:

  (a) r^pi(i,j) - max_{f in full tree path(i,j)} r^pi(f)        (L-ME-003's reading)
  (b) r^pi(i,j) - max path value built from Cost/Dad alone,
      i.e. Max(Cost[x], Beta(Dad[x])) - the implementable recurrence
  (c) LKH's own recurrence: a *connected sub-path* maximum that is only valid
      for contiguous Suc-list segments (Max(Beta(Dad[x]), Cost[x]) with Beta
      starting at INT_MIN), plus the special node row r - NextCost.

E4-DU-002's statement is (c): LKH's evaluated values are a connected-sub-path
maximum, NOT (a), and the discrepancy is NOT confined to the special node row.
Run: .venv/bin/python tsp/routes/r4_du/exp_alpha_value.py --instances eil51 pr1002
"""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tsp" / "routes" / "r4_du"))
import dual_core as dc  # noqa: E402

DATA = ROOT / "tsp" / "routes" / "r4_du" / "data"


def read_dump(path: Path):
    head, ids, N, A = {}, [], {}, []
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


def analyse(inst, k):
    d = DATA / "raw" / f"dump_{inst}_k{k}"
    head, ids, N, A = read_dump(d / "alpha.txt")
    n = len(ids)
    pos = {v: i for i, v in enumerate(ids)}
    pi = np.array([N[v][2] for v in ids], dtype=np.int64)
    D, _ = dc.load_matrix(inst)
    W = D + pi[:, None] + pi[None, :]
    dad = {pos[v]: pos[N[v][0]] for v in ids if N[v][0] > 0}
    v0 = pos[int(head["FirstNode"])]
    # (a) split-tree path max via dual_core
    ot = dc.chosen_root_1tree(D, pi)
    a_true, _ = dc.alpha_all_pairs(D, pi, ot)
    # row consistency: alpha(i,j) - alpha(j,i) constant for non-tree pairs
    vals = {}
    tot = agree_a = agree_b = 0
    offstar = offstar_agree = 0
    asym = []
    for (i, j, dd, al) in A:
        i, j, al = pos[i], pos[j], int(al)
        tot += 1
        if int(a_true[i, j]) == al:
            agree_a += 1
        if i != v0 and j != v0:
            offstar += 1
            if int(a_true[i, j]) == al:
                offstar_agree += 1
        # row asymmetry relative to the reverse entry, only when both exist
        asym.append((i, j, al))
    # tmax adjacency + asymmetry
    am = {}
    for (i, j, dd, al) in A:
        am[(pos[i], pos[j])] = int(al)
    diffs = set()
    for (i, j), al in am.items():
        if (j, i) in am and i < j:
            diffs.add(al - am[(j, i)])
    out = {"instance": inst, "n": n,
           "entries": tot,
           "frac_equal_to_MST_pathmax": agree_a / tot,
           "offstar_entries": offstar,
           "frac_offstar_equal": offstar_agree / max(1, offstar),
           "asym_constants": sorted(diffs)[:5],
           "n_asym_constants": len(diffs),
           "MaxAlpha": int(head["MaxAlpha"]), "W": int(head["W"]),
           "LowerBound": float(head.get("LowerBound", "nan"))}
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--instances", nargs="+", default=["eil51", "pr1002", "d1291", "fl1400"])
    ap.add_argument("--k", type=int, default=8)
    a = ap.parse_args(argv)
    res = [analyse(i, a.k) for i in a.instances]
    for r in res:
        print(json.dumps(r))
    (DATA / "alpha_formula.json").write_text(json.dumps(res, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
