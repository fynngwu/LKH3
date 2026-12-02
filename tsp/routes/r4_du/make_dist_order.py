"""Build R4_CAND_ORDER files: each node's candidates re-ordered by DISTANCE.

Motivation (E4-DU-001): LKH's k=8 candidate *multiset* is 93 % inside the 8-NN
ball, but its order is alpha (a tree-relative quantity that inverts distance by
construction, L4-DU-001).  This script keeps the multiset identical and reorders
each node's list by transformed distance c_ij only.  The comparison at equal
budget tests whether the dual ordering helps the search at all.

Format expected by R4ApplyCandidateOrder (vendor/builds/r4-src/SRC/LKH.c:210):
    <n>
    <from-id> <to-id> <to-id> ...      n lines, ids 1-based
"""
from __future__ import annotations
import sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tsp" / "routes" / "r4_du"))
import dual_core as dc  # noqa: E402


def cand_lists(candfile):
    lines = Path(candfile).read_text().split("\n")
    out = {}
    for l in lines[1:]:
        t = l.split()
        if not t or t[0] in ("EOF", "-1"):
            continue
        node = int(t[0]); cnt = int(t[2])
        vals = list(map(int, t[3:3 + 2 * cnt]))
        out[node] = [vals[2 * k] for k in range(cnt)]
    return out


def main(inst_list, k=8, tag="dist"):
    for inst in inst_list:
        d = ROOT / "tsp" / "routes" / "r4_du" / "data" / "raw" / f"dump_{inst}_k{k}"
        cand = cand_lists(d / "cand.txt")
        D, _ = dc.load_matrix(inst)
        n = D.shape[0]
        lines = [str(n)]
        for i in range(1, n + 1):
            targets = cand.get(i, [])
            targets.sort(key=lambda j: (int(D[i - 1, j - 1]), j))
            lines.append(" ".join([str(i)] + [str(j) for j in targets]))
        out = d / f"order_{tag}.txt"
        out.write_text("\n".join(lines) + "\n")
        print(inst, "->", out, "nodes", len(cand))
    return 0


if __name__ == "__main__":
    insts = sys.argv[1:] or ["pr1002", "d1291", "nrw1379", "fl1400", "d1655", "pr2392"]
    sys.exit(main(insts))
