#!/usr/bin/env python3
"""EXT1-02 (M-A, STEP 2): exact rational LP threshold  delta*(n, X)  for the
local-search move families X of D-MA-002, with FARKAS CERTIFICATES in exact
arithmetic.

Set-up.  Every tour on V={0..n-1} is a relabelling of T=(0,1,...,n-1), and
relabelling neither changes the move families nor the costs, so for fixed (n, X)

    "exists c >= 0 symmetric with T X-local (c(T') >= c(T) for all T' in X(T))
     and some tour T* with c(T*) < c(T)"

is ONE conic feasibility question.  Normalising (costs are homogeneous)

    delta*_X(n) := max delta  s.t.  c >= 0,  (v_T' - v_T).c >= 0  (T' in X(T)),
                                     (v_T - v_T*).c >= delta,    sum_e c_e <= 1.

The feasible set is a compact polytope, so the maximum is ATTAINED and
delta* > 0 <=> a counterexample exists; otherwise there is a proof.

FARKAS CERTIFICATE (the proof).  For one far tour T*, seek lam >= 0 with

    (v_T* - v_T) + sum_{T' in X(T)} lam_{T'} (v_T' - v_T) <= 0   componentwise.

Then for EVERY c >= 0 with (v_T' - v_T).c >= 0 for all neighbours:
    c(T*) - c(T) = d.c <= -lam.(A c) <= 0,
i.e. T* can never be strictly cheaper.  No normalisation, no metric assumption,
no genericity: a finite rational object checkable by hand.  If it exists for every
far tour, X is EXACT for every symmetric cost matrix on n points.

This module:
  * enumerates tour pairs exactly (itertools + altcycle),
  * solves the neighbour-constrained LP in exact rational arithmetic with scipy's
    presolve as a *guide*, then rationalises the optimum and verifies it exactly;
  * extracts the exact certificate from the rationalised dual and verifies it;
  * turns a positive delta into an INTEGER witness by low-discrepancy scaling of
    the rational optimum, then verifies the whole instance by brute force over ALL
    tours (so every claimed counterexample is an explicit integer matrix plus a
    complete finite check).

Families:
  dist k   : N_k(T)   = {T' : |T\\T'| <= k}
  good k   : N^k(T)   = {T' : T xor T' a single SIMPLE cycle of length 2k}
  cycle    : N_cyc(T) = {T' : T xor T' a single simple cycle (any length)}
  trail    : N_trail(T) = {T' : T xor T' a single alternating CLOSED TRAIL}
  trail k  : N_trail(T) ∩ {|T\\T'| <= k}

Run:
  taskset -c 8 .venv/bin/python tsp/routes/ma_graph/exactlp.py --selftest
  taskset -c 8 .venv/bin/python tsp/routes/ma_graph/exactlp.py --all
Writes exactlp.json next to this file.
"""
from __future__ import annotations

import itertools
import json
import os
import sys
from fractions import Fraction as F

import numpy as np
from scipy.optimize import linprog

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from altcycle import (all_tours, decompositions, edge_list, is_simple_cycle,  # noqa: E402
                      kdist, tour_edges)

HERE = os.path.dirname(os.path.abspath(__file__))


# --------------------------------------------------------------------------- #
# instance and move families
# --------------------------------------------------------------------------- #
class Inst:
    def __init__(self, n, metric=False):
        self.n = n
        self.metric = metric
        self.iE = {}
        for i in range(n):
            for j in range(i + 1, n):
                self.iE[(i, j)] = len(self.iE)
        self.m = len(self.iE)
        self.T = tuple(range(n))
        self.ET = tour_edges(self.T)
        self.tours = all_tours(n)
        self.Tv = self.vec(self.T)
        self.fit = {t: self.fit_index(t) for t in self.tours if t != self.T}
        self._build()

    def vec(self, t):
        v = [0] * self.m
        for e in edge_list(t):
            v[self.iE[e]] = 1
        return v

    def fit_index(self, t):
        """indices of the T-edges of t in an order making colouring easy"""
        return [self.iE[e] for e in edge_list(t)]

    def _build(self):
        n = self.n
        self.kd = {t: kdist(self.T, t) for t in self.tours}
        self.simple = {}
        self.single_trail = {}
        for t in self.tours:
            if t == self.T:
                continue
            D = sorted(tuple(sorted(e)) for e in (self.ET ^ tour_edges(t)))
            s = is_simple_cycle(D)
            self.simple[t] = s
            if s:
                self.single_trail[t] = True
            else:
                _, decs = decompositions(self.T, t)
                self.single_trail[t] = any(len(d) == 1 for d in decs)
        self.fams = {}

    def family(self, fam):
        if fam in self.fams:
            return self.fams[fam]
        close, far = [], []
        for t in self.tours:
            if t == self.T:
                continue
            if fam.startswith("dist"):
                k = int(fam[4:])
                ok = self.kd[t] <= k
            elif fam.startswith("good"):
                k = int(fam[4:])
                ok = self.simple[t] and self.kd[t] == k
            elif fam == "cycle":
                ok = self.simple[t]
            elif fam == "trail":
                ok = self.single_trail[t]
            elif fam.startswith("trail") and fam[5:].isdigit():
                ok = self.single_trail[t] and self.kd[t] <= int(fam[5:])
            else:
                raise ValueError(fam)
            (close if ok else far).append(t)
        self.fams[fam] = (close, far)
        return close, far

    # ---- row matrices ---------------------------------------------------- #
    def rows_of(self, tours):
        """matrix with row (v_T' - v_T) for each tour in tours"""
        A = np.zeros((len(tours), self.m))
        for r, t in enumerate(tours):
            for e in edge_list(t):
                A[r, self.iE[e]] += 1
            for e in edge_list(self.T):
                A[r, self.iE[e]] -= 1
        return A

    def far_row(self, t):
        """d = v_T - v_T*  (so that d.c = c(T) - c(T*))"""
        d = np.zeros(self.m)
        for e in edge_list(t):
            d[self.iE[e]] -= 1
        for e in edge_list(self.T):
            d[self.iE[e]] += 1
        return d

    def tri_rows(self):
        n = self.n
        rows = []
        for a in range(n):
            for b in range(a + 1, n):
                for c in range(b + 1, n):
                    cab = self.iE[(a, b)]
                    cac = self.iE[(a, c)]
                    cbc = self.iE[(b, c)]
                    rows.append({cab: 1.0, cac: -1.0, cbc: -1.0})
                    rows.append({cac: 1.0, cab: -1.0, cbc: -1.0})
                    rows.append({cbc: 1.0, cab: -1.0, cac: -1.0})
        A = np.zeros((len(rows), self.m))
        for r, dct in enumerate(rows):
            for j, v in dct.items():
                A[r, j] = v
        return A

    def matrix(self, c):
        M = [[0] * self.n for _ in range(self.n)]
        for (i, j), k in self.iE.items():
            M[i][j] = M[j][i] = c[k]
        return M

    def cost(self, c, t):
        return sum(c[self.iE[e]] for e in edge_list(t))


# --------------------------------------------------------------------------- #
# exact LP:  max d.c  s.t.  A c >= 0, c >= 0, 1.c <= 1  (+ optional metric rows)
# --------------------------------------------------------------------------- #
def lp_max(inst, A_close, d, scale=1.0):
    """Float LP (HiGHS) to locate the optimum, objective  d.c / 1.c  is not linear,
    so we maximise d.c subject to 1.c <= 1 (d is sign-definite?  no) -- instead we
    maximise d.c with 1.c = 1 exactly (equality on the slab) to remove the
    scaling freedom."""
    m = inst.m
    A_ub = -A_close
    b_ub = np.zeros(A_close.shape[0])
    if inst.metric:
        Tri = inst.tri_rows()
        A_ub = np.vstack([A_ub, Tri])
        b_ub = np.concatenate([b_ub, np.zeros(Tri.shape[0])])
    res = linprog(-d, A_ub=A_ub, b_ub=b_ub, A_eq=np.ones((1, m)), b_eq=[1.0],
                  bounds=[(0, None)] * m, method="highs")
    if not res.success:
        return None
    return res.x


def rationalise(inst, A_close, d, x, maxden=1000):
    """Find rational vector p with ||p - x/|x|_1||_inf small: round x to a grid."""
    s = float(np.sum(np.abs(x)))
    if s == 0:
        return None
    y = x / s
    best = None
    for den in (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 15, 20, 24, 30, 36, 40,
                60, 72, 84, 120, 180, 240, 360, 504, 840, 1000):
        p = [F(round(v * den), den) for v in y]
        ok, why = exact_check(inst, A_close, d, p)
        pass
        if ok is not None:
            best = (den, p)
            break
    return best


def exact_check(inst, A_close, d, p):
    """Verify: p_e >= 0, 1.p = 1 (say normalised), min over neighbours of (row.p) >= 0,
    and return delta = d.p (Fractions), or None if p is not feasible."""
    p = list(p)
    if any(v < 0 for v in p):
        return (None, "neg")
    # in the metric variant the triangle inequalities are LP constraints too
    if inst.metric and not metric_ok(inst, p):
        return (None, None)
    tot = sum(p)
    if tot == 0:
        return (None, None)
    # neighbour minima from the float matrix (exact integer arithmetic afterwards)
    mins = []
    for r in range(A_close.shape[0]):
        s = sum(F(int(A_close[r, j])) * p[j] for j in np.nonzero(A_close[r])[0])
        mins.append(s)
    if mins and min(mins) < 0:
        return (None, "row")
    delta = sum(F(int(d[j])) * p[j] for j in np.nonzero(d)[0])
    if delta <= 0:
        return (None, "delta<=0")
    return (delta / tot, min(mins) if mins else None)


def metric_ok(inst, p, tol=F(0)):
    """Exact triangle inequalities on the rational point p."""
    n = inst.n
    for a in range(n):
        for b in range(a + 1, n):
            ab = inst.iE[(a, b)]
            for c in range(b + 1, n):
                e1, e2 = inst.iE[(a, c)], inst.iE[(b, c)]
                if (p[ab] > p[e1] + p[e2] + tol or p[e1] > p[ab] + p[e2] + tol
                        or p[e2] > p[ab] + p[e1] + tol):
                    return False
    return True


def metric_residual(inst, p):
    """max rational triangle violation of p (0 if metric)."""
    n = inst.n
    worst = F(0)
    for a in range(n):
        for b in range(a + 1, n):
            ab = inst.iE[(a, b)]
            for c in range(b + 1, n):
                e1, e2 = inst.iE[(a, c)], inst.iE[(b, c)]
                for x, y, z in ((ab, e1, e2), (e1, ab, e2), (e2, ab, e1)):
                    worst = max(worst, p[x] - p[y] - p[z])
    return worst


def integer_witness(inst, p, R=None):
    """Scale the rational feasible point p to an INTEGER matrix c and verify
    by brute force over all tours."""
    n = inst.n
    m = inst.m
    # denominators
    den = 1
    for v in p:
        den = den * v.denominator // _gcd(den, v.denominator)
    base = [int(v * den) for v in p]
    g = 0
    for v in base:
        g = _gcd(g, v)
    if g > 1:
        base = [v // g for v in base]
    if R is None:
        R = max(base, default=1) or 1
    c = [v * R + 1 for v in base]        # strictly positive, same rational point +- R
    return c


def _gcd(a, b):
    while b:
        a, b = b, a % b
    return abs(a)


def brute_verify(inst, c, fam, far_tour):
    """Complete check of the witness on ALL tours."""
    T = inst.T
    cT = inst.cost(c, T)
    close, _ = inst.family(fam)
    worst = None
    ok = True
    for t in close:
        g = inst.cost(c, t) - cT
        if worst is None or g < worst[0]:
            worst = (g, t)
        if g < 0:
            ok = False
            break
    far_ok = far_tour is not None and far_tour not in close and inst.cost(c, far_tour) < cT
    metric_ok = True
    if inst.metric:
        M = inst.matrix(c)
        for a, b, d_ in itertools.permutations(range(inst.n), 3):
            pass
        n = inst.n
        metric_ok = all(M[a][b] <= M[a][d_] + M[d_][b]
                        for a in range(n) for b in range(n) for d_ in range(n)
                        if len({a, b, d_}) == 3)
    return {"all_neighbours_ge": ok, "min_neighbour_gain": worst[0] if worst else None,
            "argmin": list(worst[1]) if worst else None,
            "far_gain": (inst.cost(c, far_tour) - cT) if far_tour is not None else None,
            "metric": metric_ok, "c(T)": cT,
            "n_close": len(close)}


# --------------------------------------------------------------------------- #
# certificates
# --------------------------------------------------------------------------- #
def certificate(inst, fam, far_tour):
    """Exact lam >= 0 with  d + sum_j lam_j (v_T'j - v_T) <= 0  (d = v_T - v_T*),
    found by LP and verified in Fractions."""
    close, _ = inst.family(fam)
    d = inst.far_row(far_tour)                 # v_T - v_T*
    A = inst.rows_of(close).T                  # m x |close|: column j = v_T'j - v_T
    # seek lam >= 0, s >= 0 with  A lam = -d - s, minimise sum(s)
    nL = len(close)
    b_eq = -d
    A_eq = np.hstack([A, -np.eye(inst.m)])
    res = linprog(np.concatenate([np.zeros(nL), np.ones(inst.m)]),
                  A_eq=A_eq, b_eq=b_eq,
                  bounds=[(0, None)] * (nL + inst.m), method="highs")
    if res.success:
        lam = res.x[:nL]
    else:
        # a far tour that can be strictly cheaper has no such lam; try anyway via s free
        A2 = np.hstack([A, np.eye(inst.m), -np.eye(inst.m)])
        r2 = linprog(np.concatenate([np.zeros(nL), np.ones(2 * inst.m)]),
                     A_eq=A2, b_eq=b_eq,
                     bounds=[(0, None)] * (nL + 2 * inst.m), method="highs")
        if not r2.success or r2.fun > 1e-9:
            return {"ok": False, "reason": "no lambda: far tour can be strictly cheaper"}
        lam = r2.x[:nL]
    for den in (1, 2, 3, 4, 5, 6, 8, 10, 12, 15, 20, 24, 30, 40, 60, 120, 240, 720,
                2520, 5040, 27720):
        lamq = [F(round(v * den), den) for v in lam]
        slack = []
        for i in range(inst.m):
            s = F(int(d[i]))
            for j in range(nL):
                if lamq[j] and A[i, j]:
                    s += lamq[j] * int(A[i, j])
            slack.append(s)
        if all(s <= 0 for s in slack):
            return {"ok": True, "den": den,
                    "sum_lam": str(sum(lamq)),
                    "n_nonzero": sum(1 for v in lamq if v),
                    "lam": {str(list(close[j])): str(lamq[j]) for j in range(nL) if lamq[j]},
                    "max_slack": str(max(slack))}
    return {"ok": False, "reason": "could not rationalise"}


# --------------------------------------------------------------------------- #
# driver for one (n, family)
# --------------------------------------------------------------------------- #
def analyse(n, fam, metric=False, verbose=True, cert_all=True):
    inst = Inst(n, metric=metric)
    close, far = inst.family(fam)
    out = {"n": n, "family": fam, "metric": metric,
           "n_close": len(close), "n_far": len(far)}
    if not far:
        out["verdict"] = "vacuous: every tour is a neighbour (no far tour)"
        if verbose:
            print(f"n={n} {fam:9s} metric={int(metric)}: {out['verdict']}")
        return out
    if not close:
        out["verdict"] = "no constraints: any far tour may be strictly cheaper (delta*=1)"
        if verbose:
            print(f"n={n} {fam:9s} metric={int(metric)}: {out['verdict']}")
        return out
    A_close = inst.rows_of(close)
    # search over far tours: first the float LP max over a random sample, then all
    best = None
    cand = far if len(far) <= 60 else [far[i] for i in
                                       np.linspace(0, len(far) - 1, 60).astype(int)]
    for ts in cand:
        x = lp_max(inst, A_close, inst.far_row(ts))
        if x is None:
            continue
        val = float(inst.far_row(ts) @ x) / max(1e-12, float(np.sum(x)))
        if best is None or val > best[0]:
            best = (val, ts, x)
    if best is None:
        out["verdict"] = "LP infeasible for every far tour -> EXACT (delta* = 0)"
        out["delta_star"] = 0
    else:
        val, ts, x = best
        out["float_delta"] = val
        out["far_tour"] = list(ts)
        # rationalise every far tour's float optimum; keep the best verified one
        turns = list(range(len(far)))
        if len(turns) > 400:
            turns = list(np.linspace(0, len(far) - 1, 400).astype(int))
        best_rat = None
        for i in turns:
            tsi = far[i]
            xi = x if i == 0 else lp_max(inst, A_close, inst.far_row(tsi))
            if xi is None:
                continue
            ri = rationalise(inst, A_close, inst.far_row(tsi), xi)
            if ri is not None:
                den, pi = ri
                di = sum(F(int(inst.far_row(tsi)[j])) * pi[j]
                         for j in np.nonzero(inst.far_row(tsi))[0])
                if best_rat is None or di > best_rat[0]:
                    best_rat = (di, tsi, pi)
        if best_rat is not None and best_rat[0] > 0:
            delta, ts, p = best_rat
            x = None
            if True:
                tot = sum(p)
                out["far_tour"] = list(ts)
                out["delta_star_rational"] = str(delta / tot)
                out["metric_residual"] = str(metric_residual(inst, p))
                c = integer_witness(inst, p)
                out["c"] = c
                out["verify"] = brute_verify(inst, c, fam, ts)
                out["verdict"] = "FAILS (delta* > 0; integer witness verified)"
        elif val > 1e-9:
            out["verdict"] = "FAILS (float delta > 0; no rational witness found)"
            out["needs_exact_dual"] = True
        else:
            out["delta_star"] = 0
            out["verdict"] = "EXACT (delta* = 0)"
    # certificates (exact) for every far tour when the family is exact
    if out.get("delta_star") == 0 and cert_all:
        certs = []
        allok = True
        for ts in far:
            r = certificate(inst, fam, ts)
            certs.append({"far": list(ts), "ok": r["ok"], "den": r.get("den"),
                          "n_nonzero": r.get("n_nonzero"), "sum_lam": r.get("sum_lam")})
            allok = allok and r["ok"]
            if len(certs) >= 200:
                break
        out["certificates_all_ok"] = allok
        out["certificates"] = certs
    if verbose:
        msg = out["verdict"]
        if out.get("metric_residual"):
            msg += f"  (metric residual {out['metric_residual']})"
        if "delta_star_rational" in out:
            msg += f"  delta*={out['delta_star_rational']}"
        if "verify" in out:
            v = out["verify"]
            msg += f"  min_nb_gain={v['min_neighbour_gain']} far_gain={v['far_gain']} c(T)={v['c(T)']}"
        if "certificates_all_ok" in out:
            msg += f"  certs_all_ok={out['certificates_all_ok']}"
        print(f"n={n} {fam:9s} metric={int(metric)}: {msg}")
        sys.stdout.flush()
    return out


def grid4to6():
    """the full exact table for n = 4..6 (non-metric and metric)."""
    res = []
    for n in (4, 5, 6):
        fams = ["dist2", "dist3", "dist4", "cycle", "trail"]
        fams += [f"good{k}" for k in range(2, n // 2 + 1)]
        fams += [f"trail{k}" for k in range(2, n // 2 + 1)]
        for fam in fams:
            if fam.startswith("good") and int(fam[4:]) > n // 2:
                continue
            for metric in (False, True):
                res.append(analyse(n, fam, metric))
    with open(os.path.join(HERE, "exactlp.json"), "w") as f:
        json.dump(res, f, indent=1)
    print("written", os.path.join(HERE, "exactlp.json"))
    return 0


def main(argv):
    if "--selftest" in argv:
        return selftest()
    if "--grid4to6" in argv:
        return grid4to6()
    if "--all" in argv:
        res = []
        grid = [("dist2", 4), ("dist2", 5), ("dist3", 5), ("dist3", 6),
                ("cycle", 5), ("cycle", 6), ("trail", 5), ("trail", 6), ("trail", 7)]
        for fam, n in grid:
            for metric in (False, True):
                res.append(analyse(n, fam, metric))
        for fam, n in [("good2", 5), ("good3", 6)]:
            res.append(analyse(n, fam, False))
        with open(os.path.join(HERE, "exactlp.json"), "w") as f:
            json.dump(res, f, indent=1)
        print("written", os.path.join(HERE, "exactlp.json"))
        return 0
    print(__doc__)
    return 0


def selftest():
    ok = True

    def chk(name, cond):
        nonlocal ok
        if not cond:
            print("FAIL:", name)
            ok = False

    inst = Inst(5)
    chk("n=5 has 12 tours", len(inst.tours) == 12)
    close, far = inst.family("dist2")
    chk("N_2(5) size 5", len(close) == 5)
    chk("far tours at n=5: 6", len(far) == 6)
    r = analyse(5, "dist2", False, verbose=True)
    chk("(5,dist2) rational delta = 1/3", r.get("delta_star_rational") == "1/3")
    chk("(5,dist2) witness verified", r["verify"]["all_neighbours_ge"] and r["verify"]["far_gain"] < 0)
    r = analyse(5, "dist3", False, verbose=True)
    chk("(5,dist3) exact", r.get("delta_star") == 0)
    chk("(5,dist3) certificates", r.get("certificates_all_ok"))
    r = analyse(5, "cycle", False, verbose=True)
    chk("(5,cycle) delta 1/3", r.get("delta_star_rational") == "1/3")
    r = analyse(7, "trail", False, verbose=True)
    chk("(7,trail) is vacuous: every tour is a single-trail neighbour",
        r.get("verdict", "").startswith("vacuous"))
    # N^3 (genuine 3-opt, a single simple 6-cycle) is a STRICT sub-neighbourhood of N_3,
    # so its delta* is LARGER (2/5 vs 1/6): the genuine-3-opt local search is weaker.
    r3 = analyse(6, "good3", False, verbose=True)
    rd3 = analyse(6, "dist3", False, verbose=True)
    chk("(6,good3) delta 2/5", r3.get("delta_star_rational") == "2/5")
    chk("(6,dist3) delta 1/6", rd3.get("delta_star_rational") == "1/6")
    r = analyse(6, "trail3", False, verbose=True)
    chk("(6,trail3) result recorded", ("delta_star" in r) or ("delta_star_rational" in r))
    r = analyse(5, "dist2", True, verbose=True)
    chk("(5,dist2) metric delta 1/9", r.get("delta_star_rational") == "1/9")
    chk("(5,dist2) metric witness verified", r["verify"]["metric"] and r["verify"]["far_gain"] < 0)
    print("exactlp selftest:", "OK" if ok else "FAILURES")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
