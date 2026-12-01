#!/usr/bin/env python3
"""EXT1-02 (M-A): exact minimal-scale thresholds for k-opt / single-exchange
local optimality, and *certificates* for the exact cases.

Question.  For which (n, k) does there exist a symmetric cost matrix c >= 0 and
a tour T that is k-opt-local (c(T') >= c(T) for every tour T' with
|T \\ T'| <= k) but not optimal?

Reduction (EXT1-02).  Every tour is a relabelling of T = (0,1,...,n-1) and c
enters homogeneously, so for fixed (n,k) the question is ONE linear program per
candidate far tour T*:

    delta*(n,k,T*) = max  delta
      s.t.  c >= 0,  sum_e c_e <= 1,
            c(T') - c(T) >= 0            for all tours T' with 0 < |T\\T'| <= k,
            c(T) - c(T*) >= delta.

delta* := max over T* with |T\\T*| > k.   delta* > 0  <=>  counterexample exists.
The feasible set is a closed bounded polytope, so the maximum is ATTAINED; hence
delta* = 0 means "no counterexample" (the Lead's note "(sup, not attained)" is
wrong on that point -- see the record L-MA-003).

Certificate for delta* = 0 (Farkas, elementary).  Multiply the neighbour
inequalities by lambda >= 0 and add:  if  lambda >= 0 and
    (v_T - v_{T*}) + sum_{T'} lambda_{T'} (v_T - v_{T'}) <= 0   componentwise
then for every c >= 0 with c(T') >= c(T) we get c(T) - c(T*) <= 0.  This is a
finite, exactly checkable arithmetic object; we extract it, rationalise it
(Fraction), and verify it in exact arithmetic.  It is the honest proof of the
exact cases, not a numerical artefact.

Variants computed:
  mode="distance"     : neighbourhood {T' : |T\\T'| <= k}   (the primary object)
  mode="single_cycle" : strict D-MA-002 N_cyc, T xor T' a single SIMPLE cycle
  mode="single_trail" : corrected single exchange, T xor T' a single alternating
                        CLOSED TRAIL (can revisit vertices)

Run:
  taskset -c 8 .venv/bin/python tsp/routes/ma_graph/lpthresh.py
  taskset -c 8 .venv/bin/python tsp/routes/ma_graph/lpthresh.py --selftest
  taskset -c 8 .venv/bin/python tsp/routes/ma_graph/lpthresh.py --quick
Writes lpthresh.json next to this file.
"""
from __future__ import annotations

import itertools
import json
import os
import sys
from fractions import Fraction

import numpy as np
from scipy.optimize import linprog

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from altcycle import (all_tours, edge, exchange_tour, is_simple_cycle,  # noqa: E402
                      kdist, n_trails_minmax, symdiff_coloured, tour_cost,
                      tour_edges)

HERE = os.path.dirname(os.path.abspath(__file__))


# --------------------------------------------------------------------------- #
# LP machinery
# --------------------------------------------------------------------------- #


class Instance:
    """Edge-index bookkeeping for K_n."""

    def __init__(self, n):
        self.n = n
        self.idx = {}
        for i in range(n):
            for j in range(i + 1, n):
                self.idx[(i, j)] = len(self.idx)
        self.m = len(self.idx)
        self.tours = all_tours(n)
        self.T = tuple(range(n))
        self.ET = tour_edges(self.T)
        self.v = {t: self.vec(t) for t in self.tours}
        self.triples = []
        for a in range(n):
            for b in range(n):
                for c in range(n):
                    if len({a, b, c}) == 3:
                        self.triples.append(
                            (self.idx[edge(a, b)], self.idx[edge(a, c)],
                             self.idx[edge(b, c)]))
        self.kd = {t: kdist(self.T, t) for t in self.tours}

    def vec(self, t):
        v = np.zeros(self.m)
        n = len(t)
        for i in range(n):
            v[self.idx[edge(t[i], t[(i + 1) % n])]] += 1
        return v

    def matrix(self, x):
        c = [[0.0] * self.n for _ in range(self.n)]
        for (i, j), k in self.idx.items():
            c[i][j] = c[j][i] = float(x[k])
        return c

    def close_far(self, mode, k):
        if mode == "distance":
            close = [t for t in self.tours if 0 < self.kd[t] <= k]
            far = [t for t in self.tours if self.kd[t] > k]
        elif mode == "single_cycle":
            close, far = [], []
            for t in self.tours:
                if t == self.T:
                    continue
                D = sorted(tuple(sorted(e)) for e in (self.ET ^ tour_edges(t)))
                (close if is_simple_cycle(D) else far).append(t)
        elif mode == "single_trail":
            close, far = [], []
            for t in self.tours:
                if t == self.T:
                    continue
                nt = n_trails_minmax(self.T, t)[2]
                (close if nt == 1 else far).append(t)
        else:
            raise ValueError(mode)
        return close, far


def solve(inst, mode, k, metric, far_subset=None):
    """Max over far tours of the LP value; returns dict with the argmax witness."""
    close, far = inst.close_far(mode, k)
    if far_subset is not None:
        far = [t for t in far if t in far_subset]
    if not far:
        return {"n": inst.n, "k": k, "mode": mode, "metric": metric,
                "verdict": "vacuous (no far tour)", "delta": None,
                "n_close": len(close), "n_far": 0}
    if not close:
        return {"n": inst.n, "k": k, "mode": mode, "metric": metric,
                "verdict": "NO CONSTRAINT SET: any far tour may be cheaper",
                "delta": None, "n_close": 0, "n_far": len(far)}
    rows, bub = [], []
    A = np.array([inst.v[inst.T] - inst.v[t] for t in close])   # c(T')>=c(T)
    rows.append(np.hstack([A, np.zeros((A.shape[0], 1))]))
    bub.append(np.zeros(A.shape[0]))
    if metric:
        M = np.zeros((len(inst.triples), inst.m + 1))
        for r, (p, q, s) in enumerate(inst.triples):
            M[r, p], M[r, q], M[r, s] = 1.0, -1.0, -1.0
        rows.append(M)
        bub.append(np.zeros(len(inst.triples)))
    rows.append(np.concatenate([np.ones(inst.m), [0.0]])[None, :])
    bub.append(np.array([1.0]))
    base_A = np.vstack(rows)
    base_b = np.concatenate(bub)
    obj = np.concatenate([np.zeros(inst.m), [-1.0]])
    bounds = [(0, None)] * inst.m + [(None, None)]
    best = None
    for ts in far:
        row = np.concatenate([-(inst.v[inst.T] - inst.v[ts]), [1.0]])[None, :]
        r = linprog(obj, A_ub=np.vstack([base_A, row]),
                    b_ub=np.concatenate([base_b, np.array([0.0])]),
                    bounds=bounds, method="highs")
        if not r.success:
            continue
        if best is None or r.x[inst.m] > best[0]:
            best = (float(r.x[inst.m]), ts, r.x[:inst.m].copy())
    if best is None:
        return {"n": inst.n, "k": k, "mode": mode, "metric": metric,
                "verdict": "LP infeasible for every far tour -> exact",
                "delta": None, "n_close": len(close), "n_far": len(far)}
    delta, ts, x = best
    c = inst.matrix(x)
    return {"n": inst.n, "k": k, "mode": mode, "metric": metric,
            "verdict": "FAILS" if delta > 1e-9 else "exact (delta*=0)",
            "delta": delta, "far_tour": list(ts), "c": c,
            "n_close": len(close), "n_far": len(far),
            "kdist_far": inst.kd[ts],
            "cost_T": tour_cost(c, inst.T), "cost_far": tour_cost(c, ts)}


def certificate(inst, mode, k, far_tour):
    """Farkas certificate that far_tour can never be strictly cheaper:
    find lambda >= 0 with (v_T - v_{T*}) + sum lambda (v_T - v_{T'}) <= 0.
    Rationalise and verify exactly with Fraction."""
    close, _ = inst.close_far(mode, k)
    d = inst.v[inst.T] - inst.v[far_tour]
    A = np.array([inst.v[inst.T] - inst.v[t] for t in close]).T     # m x |close|
    # maximise t s.t. A lam <= -d - t*1, lam >= 0, t <= 0
    Gm = np.hstack([A, np.ones((inst.m, 1))])
    res = linprog(np.array([0.0] * len(close) + [-1.0]),
                  A_ub=Gm, b_ub=-d,
                  A_eq=None, b_eq=None,
                  bounds=[(0, None)] * len(close) + [(None, 0)], method="highs")
    if not res.success:
        return {"ok": False, "reason": "certificate LP infeasible: " + res.message}
    lam = res.x[:len(close)]
    # exact rational reconstruction + verification
    for maxden in (1, 2, 3, 4, 5, 6, 8, 10, 12, 15, 20, 24, 30, 40, 60, 120,
                   240, 360, 720, 5040, 100000):
        lamq = [Fraction(float(v)).limit_denominator(maxden) for v in lam]
        slack = [Fraction(float(d[i])) + sum(
            lamq[j] * Fraction(float(A[i, j])) for j in range(len(close)))
            for i in range(inst.m)]
        if all(s <= 0 for s in slack):
            nz = {tuple(close[j]): str(lamq[j]) for j in range(len(close))
                  if lamq[j] != 0}
            return {"ok": True, "maxden": maxden, "n_nonzero": len(nz),
                    "lambda": nz,
                    "max_slack": str(max(slack))}
    return {"ok": False, "reason": "could not rationalise"}


# --------------------------------------------------------------------------- #
# independent verification of a witness by brute force
# --------------------------------------------------------------------------- #


def verify_witness(res, tol=1e-9):
    """Re-check a positive-delta witness from scratch: build the matrix, run over
    ALL tours, confirm k-opt locality and strict improvement of the far tour."""
    n, k, mode = res["n"], res["k"], res["mode"]
    c = res["c"]
    T = tuple(range(n))
    cT = tour_cost(c, T)
    worst = None
    for t in all_tours(n):
        if t == T:
            continue
        d = kdist(T, t)
        gain = tour_cost(c, t) - cT
        if mode == "distance":
            is_close = d <= k
        elif mode == "single_cycle":
            D = sorted(tuple(sorted(e)) for e in (tour_edges(T) ^ tour_edges(t)))
            is_close = is_simple_cycle(D)
        else:
            is_close = n_trails_minmax(T, t)[2] == 1
        if is_close:
            if worst is None or gain < worst[0]:
                worst = (gain, t)
    far = tuple(res["far_tour"])
    return {"min_close_gain": worst[0] if worst else None,
            "argmin_close": list(worst[1]) if worst else None,
            "far_gain": tour_cost(c, far) - cT,
            "ok": (worst is None or worst[0] > -tol) and
                  (tour_cost(c, far) - cT < -tol)}


# --------------------------------------------------------------------------- #
# grid
# --------------------------------------------------------------------------- #


def grid(quick=False):
    if quick:
        return [("distance", n, k, mt) for n, k in [(4, 2), (5, 2), (5, 3),
                                                    (6, 3)]
                for mt in (False, True)]
    out = []
    for n, k in [(4, 2), (5, 2), (5, 3), (6, 2), (6, 3), (6, 4), (7, 2),
                 (7, 3), (7, 4), (8, 2), (8, 3), (8, 4)]:
        for mt in (False, True):
            out.append(("distance", n, k, mt))
    for mode in ("single_cycle", "single_trail"):
        for n in (5, 6, 7, 8):
            for mt in (False, True):
                out.append((mode, n, 0, mt))
    return out


def main(argv):
    quick = "--quick" in argv
    if "--selftest" in argv:
        return selftest()
    insts = {}
    out = []
    for mode, n, k, mt in grid(quick):
        if n not in insts:
            insts[n] = Instance(n)
        r = solve(insts[n], mode, k, mt)
        if r.get("delta") is not None:
            r["verified"] = verify_witness(r)
        out.append(r)
        tag = f"{mode:13s} n={n} k={k} metric={int(mt)}"
        if r.get("delta") is None:
            print(f"{tag}: {r['verdict']}  (close={r['n_close']}, far={r['n_far']})")
        else:
            print(f"{tag}: {r['verdict']:16s} delta*={r['delta']:.4f} "
                  f"far={r['far_tour']} kd={r['kdist_far']} "
                  f"verified={r['verified']['ok']}")
        sys.stdout.flush()
    # certificates for the exact cases (proof objects)
    certs = []
    for mode, n, k, mt in grid(quick):
        if n not in insts:
            insts[n] = Instance(n)
        inst = insts[n]
        close, far = inst.close_far(mode, k)
        if not far:
            certs.append({"n": n, "k": k, "mode": mode, "metric": mt,
                          "verdict": "vacuous"})
            continue
        ok_all, det = True, []
        for ts in far:
            cc = certificate(inst, mode, k, ts)
            det.append({"far": list(ts), **{q: cc[q] for q in cc if q != "lambda"},
                        "n_nonzero": cc.get("n_nonzero")})
            ok_all = ok_all and cc["ok"]
        certs.append({"n": n, "k": k, "mode": mode, "metric": mt,
                      "all_certified": ok_all, "detail": det,
                      "lambdas": [certificate(inst, mode, k, ts).get("lambda")
                                  for ts in far]})
        print(f"certificate {mode:13s} n={n} k={k} metric={int(mt)}: "
              f"{'OK' if ok_all else 'MISSING'}")
        sys.stdout.flush()
    payload = {"lp": out, "certificates": certs,
               "note": "delta* is attained (compact polytope); "
                       "delta*=0 <=> exact; positive delta* <=> counterexample"}
    p = os.path.join(HERE, "lpthresh.json")
    with open(p, "w") as f:
        json.dump(payload, f, indent=1)
    print("written", p)
    return 0


# --------------------------------------------------------------------------- #
# selftest
# --------------------------------------------------------------------------- #


def selftest():
    """SUPERSEDED 2026-12-02.  The values asserted here use a slack-based normalisation
    (c >= 0, sum_e c_e <= 1 with the neighbour rows set up as slacks) which is NOT the
    Sigma_e c_e = 1 normalisation of L-MA-003, so the fractions differ by a constant factor
    from the exact table.  The qualitative verdicts agree with L-MA-003 row by row.  Use
    `exactlp.py --selftest` for the exact values."""
    ok = True

    def chk(name, cond):
        nonlocal ok
        if not cond:
            print("FAIL:", name)
            ok = False

    inst = Instance(5)
    # bookkeeping
    chk("n tours 5", len(inst.tours) == 12)
    chk("distance dist n=5", sorted(inst.kd.values()) == [0] + [2] * 5 + [3] * 5 + [5])

    # 5-point counterexample: LP must find a witness at (5,2), metric
    r = solve(inst, "distance", 2, True)
    chk("(5,2) metric fails", r["delta"] is not None and r["delta"] > 1e-6)
    v = verify_witness(r)
    chk("(5,2) metric witness verified", v["ok"])

    # exact cases must be certified
    for n, k, mt in [(4, 2, False), (4, 2, True), (5, 3, False), (5, 3, True)]:
        ins = Instance(n)
        close, far = ins.close_far("distance", k)
        if not far:
            chk(f"({n},{k}) vacuous", True)
            continue
        rr = solve(ins, "distance", k, mt)
        chk(f"({n},{k},m={mt}) exact", rr["delta"] is not None and rr["delta"] < 1e-9)
        for ts in far:
            cc = certificate(ins, "distance", k, ts)
            chk(f"({n},{k},m={mt}) certificate {ts}", cc["ok"])

    # strict N_cyc == N_2 at n=5, and (5,2) single_trail delta equals distance delta
    ins5 = Instance(5)
    sc = solve(ins5, "single_cycle", 0, False)
    sd = solve(ins5, "distance", 2, False)
    chk("n=5 Ncyc delta == N2 delta",
        abs(sc["delta"] - sd["delta"]) < 1e-9)
    st = solve(ins5, "single_trail", 0, False)
    chk("n=5 single-trail delta < N2 delta (strict N_cyc is NOT the trail nbhd)",
        st["delta"] < sd["delta"] - 1e-9)

    print(f"lpthresh selftest: {'OK' if ok else 'FAILURES'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
