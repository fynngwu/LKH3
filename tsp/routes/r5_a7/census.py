"""census — BRIEF step 1: the zero-gain graph census per instance family.

What is measured (exact, exhaustive over all ``(n-1)!/2`` tours)
---------------------------------------------------------------
For every instance and every declared elementary-move family

    E2  = {2-opt}
    E3  = {2-opt, Or-opt(len<=3)}      (the facility "2-opt + 3-opt" of the BRIEF,
                                        realised as 2-opt plus Or-opt-3, which is
                                        the family the descents of this route use)
    EO  = {Or-opt(len<=3)} alone

the zero-gain graph ``G_F(L)`` over the level set ``L = {c <= opt}`` (the optimum
set) is built from the **moves** (see ``zero_gain.graph``; equal cost is never
assumed to imply an edge), and reported: level-set size (= number of optimal
tours found by enumeration), number of zero-gain move pairs, connected
component sizes (exact, sorted).  A separate column reports whether the
2-opt-plus-**3-opt** graph (3-opt moves enumerated with
``local.three_opt``) connects what 2-opt alone does not.

Command (regenerates every table in E5-A7-001/E5-A7-002):

    PYTHONPATH=. .venv/bin/python -m tsp.routes.r5_a7.census --n 9 --seeds 6 --jobs 6

Output: markdown tables on stdout; JSONL raw data under ``/tmp`` (not committed).
"""
from __future__ import annotations

import argparse
import json
import sys
from multiprocessing import Pool

import numpy as np

import tsp  # noqa: F401  (path bootstrap)
from tsp.mathtools import enumerate as E, local, tourio
from tsp.routes.r5_a7 import instances as I
from tsp.routes.r5_a7 import zero_gain as Z

FAMS = {
    "E2": ("2opt",),
    "E3": ("2opt", "oropt"),
    "EO": ("oropt",),
}


def census_one(fam, n, seed, theta_slack=0):
    D = I.make(fam, n, seed)
    lo = E.all_local_optima(D)                       # (cost, tour) of every LO, sorted
    opt = lo[0][0]
    theta = opt + theta_slack
    row = {"family": fam, "n": n, "seed": seed, "opt": int(opt),
           "n_local_optima": len(lo), "theta": int(theta)}
    for name, fams in FAMS.items():
        r = Z.analyse_entry(D, theta, fams)
        row[name] = {"level": r["level_size"], "zero_pairs": r["zero_move_pairs"],
                     "components": r["components"]}
    # 3-opt: does the optimum set connect under {2-opt} + 3-opt zero-gain moves?
    lev = Z.level_tours(D, theta)
    keys = [frozenset(tourio.edges(t)) for _, t in lev]
    idx = {k: i for i, k in enumerate(keys)}
    par = list(range(len(keys)))

    def find(x):
        while par[x] != x:
            par[x] = par[par[x]]
            x = par[x]
        return x

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            par[ra] = rb

    adj = Z.graph(D, theta, ("2opt",))
    for k, nb in adj.items():
        for w in nb:
            union(idx[k], idx[w])
    for _, T in lev:
        for _, Tp in Z.three_opt_zero_edges(D, T):
            kp = frozenset(tourio.edges(Tp))
            if kp in idx:
                union(idx[frozenset(tourio.edges(T))], idx[kp])
    comps = {}
    for i in range(len(keys)):
        comps.setdefault(find(i), []).append(i)
    row["E2_plus_3opt_components"] = sorted((len(v) for v in comps.values()), reverse=True)
    return row


def _job(args):
    return census_one(*args)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", default="5,6,7,8,9")
    ap.add_argument("--seeds", type=int, default=6)
    ap.add_argument("--jobs", type=int, default=6)
    ap.add_argument("--families", default=",".join(I.families()))
    a = ap.parse_args(argv)
    ns = [int(x) for x in a.n.split(",")]
    fams = a.families.split(",")
    jobs = [(f, n, s) for f in fams for n in ns for s in range(a.seeds)]
    try:                                        # shared-memory semaphores may be blocked
        with Pool(a.jobs) as pool:
            rows = pool.map(_job, jobs)
    except (PermissionError, OSError):
        rows = [_job(j) for j in jobs]
    for r in rows:
        print("JSON " + json.dumps(r))
    # summary: per family, per n -- optimum multiplicity and component sizes
    print()
    print("| family | n | instances | opt-set size (level) | #inst with >1 optimum "
          "| E2 comps (sum of sizes, #comp) | E3 comps | EO comps | E2+3opt comps |")
    print("|---|---|---|---|---|---|---|---|---|")
    for f in fams:
        for n in ns:
            rs = [r for r in rows if r["family"] == f and r["n"] == n]
            multi = sum(1 for r in rs if r["E2"]["level"] > 1)
            lvl = [r["E2"]["level"] for r in rs]
            def comp(r, k):
                return "%d/%d" % (sum(r[k]["components"]), len(r[k]["components"]))
            print(f"| {f} | {n} | {len(rs)} | mean {np.mean(lvl):.2f} | {multi} | "
                  + " ".join(comp(r, "E2") for r in rs) + " | "
                  + " ".join(comp(r, "E3") for r in rs) + " | "
                  + " ".join(comp(r, "EO") for r in rs) + " | "
                  + " ".join("%d/%d" % (sum(r["E2_plus_3opt_components"]),
                                        len(r["E2_plus_3opt_components"])) for r in rs) + " |")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
