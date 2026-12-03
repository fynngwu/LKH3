"""migration — BRIEF step 3: the controlled migration experiment.

Design (matched move count, paired seeds)
-----------------------------------------
For one instance and one start local optimum ``S`` (fixed, declared), and for a
gamma in ``{1, 2, 3}``:

    exit operator  --(gamma moves)-->  T'
    budgeted best-improvement descent (2-opt + Or-opt, non-increasing moves)
    with ``budget = B`` accepted elementary moves

read off the final tour's local optimum and compare with ``S``.  All five
operators of the BRIEF are run on the **same paired seed** and the **same
``gamma``**: (a) ``double_bridge`` (random 4-opt kick), (b) ``zero_gain``
(random zero-gain move), (c) ``cheapest`` (least-cost change), (d)
``backbone`` (backbone-preserving Or-opt move), (e) ``controlled_walk``
(non-backtracking walk in the zero-gain graph).  Only 3-4 of them change the
tour at all at ``gamma = 1`` (see REPORT), so the *matched* budget is enforced
at ``gamma = 2, 3``.

Why the budget form ``budget = B``: the descent accepts zero-gain moves, and a
plain "descend to a local optimum" is order-unstable --
``descend - [0,1,4,3,2,5]  + [0,1,4,2,3,5]  (zero gain, 4-opt distance)`` is a
cycle for the canonical ``symmetric n=6 seed 0`` optimum
(measured: ``two_opt_gain`` 0 at ``(i,j)=(2,4)`` and 0 back).  A fixed move
budget makes every cell reproducible and stops those cycles.

Outcomes (per seed)
-------------------
``same``    final local optimum is the start ``S`` (tour identity)
``new``     a different local optimum, cost equal to ``c(S)``
``worse``   a different local optimum, cost > ``c(S)``
``better``  a local optimum of cost < ``c(S)`` (only possible if ``S`` was not
            globally optimal)

Reported per (family, operator, gamma): P(same), P(new), P(worse), P(better),
mean final cost minus ``c(S)``, and the paired comparison against
``double_bridge`` on the identical seed (McNemar-style counts).

Command:

    PYTHONPATH=. .venv/bin/python -m tsp.routes.r5_a7.migration --seeds 200 --gammas 2,3
"""
from __future__ import annotations

import argparse
import json

import numpy as np

import tsp  # noqa: F401
from tsp.mathtools import enumerate as E, tourio
from tsp.routes.r5_a7 import descent as ds
from tsp.routes.r5_a7 import instances as I
from tsp.routes.r5_a7 import kicks as K

OPS = ("double_bridge", "zero_gain", "cheapest", "backbone", "controlled_walk")


def start_optima(fam, n, seed, k=4, require_multiple=True):
    """Fixed start local optima: the ``k`` cheapest LO tours (ties by tour)."""
    D = I.make(fam, n, seed)
    lo = E.all_local_optima(D)
    opt = lo[0][0]
    # prefer a *non-optimal* start when the instance has several optima and a
    # worse local optimum (so "better" is reachable); otherwise the optimum.
    starts = [lo[0]]
    if len(lo) > 1:
        starts.append(lo[-1])                    # worst local optimum
    seen, out = set(), []
    for c, T in starts:
        key = frozenset(tourio.edges(T))
        if key not in seen:
            seen.add(key)
            out.append((int(c), list(T)))
    return D, int(opt), out


def run_cell(D, start, op, gamma, seeds, budget, rng0):
    opf = K.OPERATORS[op]
    res = []
    for s in range(seeds):
        rng = np.random.default_rng([rng0, s, OPS.index(op), gamma])
        T0 = opf(D, start, rng, gamma)
        T1, nmv, slack = ds.descend_budget(D, T0, budget=budget)
        c1 = ds.cost(D, T1)
        res.append({"seed": s, "cost": int(c1), "moves": nmv, "slack": int(slack),
                    "tour": T1})
    return res


def classify(res, start_cost, start_key):
    out = []
    for r in res:
        key = frozenset(tourio.edges(r["tour"]))
        if key == start_key:
            out.append("same")
        elif r["cost"] == start_cost:
            out.append("new")
        elif r["cost"] < start_cost:
            out.append("better")
        else:
            out.append("worse")
    return out


def summarise(labels):
    n = len(labels)
    return {k: sum(1 for x in labels if x == k) / n for k in ("same", "new", "worse", "better")}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=200)
    ap.add_argument("--gammas", default="2,3")
    ap.add_argument("--families", default=",".join(I.families()))
    ap.add_argument("--sizes", default="6,7,8,9")
    ap.add_argument("--inst-seeds", type=int, default=3)
    ap.add_argument("--budget", type=int, default=60)
    ap.add_argument("--rng0", type=int, default=12345)
    a = ap.parse_args(argv)
    gammas = [int(x) for x in a.gammas.split(",")]
    families = a.families.split(",")
    sizes = [int(x) for x in a.sizes.split(",")]
    table = []
    for fam in families:
        for n in sizes:
            for iseed in range(a.inst_seeds):
                D, opt, starts = start_optima(fam, n, iseed)
                for sc, S in starts:
                    skey = frozenset(tourio.edges(S))
                    for gamma in gammas:
                        cells = {}
                        for op in OPS:
                            res = run_cell(D, S, op, gamma, a.seeds, a.budget, a.rng0)
                            lab = classify(res, sc, skey)
                            cells[op] = {"prob": summarise(lab),
                                         "mean_final_minus_start": float(np.mean(
                                             [r["cost"] for r in res]) - sc),
                                         "labels": lab}
                        # paired comparison against the random kick
                        base = cells["double_bridge"]["labels"]
                        for op in OPS:
                            if op == "double_bridge":
                                continue
                            lab = cells[op]["labels"]
                            b_only = sum(1 for x, y in zip(base, lab) if y in ("new", "better") and x not in ("new", "better"))
                            a_only = sum(1 for x, y in zip(base, lab) if x in ("new", "better") and y not in ("new", "better"))
                            cells[op]["vs_kick"] = [a_only, b_only]
                        row = {"family": fam, "n": n, "inst_seed": iseed,
                               "start_cost": sc, "start_is_opt": sc == opt,
                               "gamma": gamma,
                               "cells": {k: {"prob": v["prob"],
                                             "mean_dc": v["mean_final_minus_start"],
                                             "vs_kick": v.get("vs_kick")} for k, v in cells.items()}}
                        table.append(row)
                        print("JSON " + json.dumps(row), flush=True)
    # markdown summary
    print()
    print("| family | n | gamma | operator | P(same) | P(new, equal cost) | P(worse) | P(better) | mean final cost - c(S) | vs random kick (kick-only, op-only) |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for r in table:
        if r["inst_seed"] != 0:
            continue
        for op in OPS:
            c = r["cells"][op]
            vk = c["vs_kick"]
            print(f"| {r['family']} | {r['n']} | {r['gamma']} | {op} | "
                  f"{c['prob']['same']:.3f} | {c['prob']['new']:.3f} | {c['prob']['worse']:.3f} | "
                  f"{c['prob']['better']:.3f} | {c['mean_dc']:+.2f} | "
                  f"{'' if vk is None else '%d, %d' % tuple(vk)} |")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
