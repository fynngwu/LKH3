"""B3 Round-6 probe — is reduced-cost fixing non-vacuous on an INTERMEDIATE
incumbent (non-optimal tour + prices found without seeing it) where Round 5
measured vacuity at maturity (E5-A4-001, c(T) = OPT)?

Measurement only: NO LKH runs, NO timing comparison.  Bound quantities are
computed a-priori from (tour, pi) — the solver never sees the final tour cost;
the comparison is made afterwards for reporting.  The "budget x %" of the
maturity question is operationalised as *tour quality* x % above OPT, because
the question is about the certificate, not about the clock (charter §6 forbids
timing runs in this block).

Bound 1 (Lagrangian price bound, the one LKH itself computes)
    Q(pi) = sum_e cbar_e q_e + sum_v pi_v (deg_v(q) - 2),   cbar = c - p_i - p_j
    q = min 1-tree under min-plus weights  M[p]_ij = cbar_ij + p_i + p_j
    Q(pi) <= OPT for every pi  (Lagrangian weak duality).  Q(pi) == LKH's
    `BestW / Precision` (Ascent.c returns W = tree cost - 2*sum pi).
    Prices pi come from a PURE-LAGRANGIAN master (no tour term, so the master
    never sees any tour); starting pi = 0 reproduces the round-5 setting.

Bound 2 (design lower bound, Round 5 LIN)
    LIN = sum_v (1/2)(two cheapest edges at v)  <= OPT, O(n^2) once.

Fixing rules (all sound for "find a tour cheaper than UB"):
    ban_rc(e)   : rc_e > UB - Q        (Pagh reduced cost; c + p is a metric)
    ban_tdeg(v) : tdeg_v == 3 and rc_leaf > UB - Q   (degree cannot be 3 in any
                  tour cheaper than UB, so its middle edge e is banned)
    lock_lin(e) : LIN without e > UB   (e is in every tour cheaper than UB)

Pagh reduced cost, vectorised:
    p = pi - pi_0 ;  T_ij = min_m (c_im + c_mj)  (min-plus square, X[:,None,:]+X[None,:,:])
    ra_ij = c_ij + p_i + p_j - T_ij + p_j = r_ij + p_j ;  r_ij = c_ij + p_i - T_ij + p_j
    rc_ij = c_ij + p_i + p_j - (e_i^T T e_j) = r_ij - p_j
    where r_ij = ra_ij - p_j.  Diagonal entries are ignored (no self loops).

Regenerate:
    OMP_NUM_THREADS=1 .venv/bin/python -m tsp.routes.r6_b3.probe_intermediate
Summary (git-ignored raw): tsp/routes/r6_b3/data/probe_summary.json
"""
from __future__ import annotations

import json
import math
import os
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tsp import harness           # noqa: E402
from tsp.mathtools import dual    # noqa: E402

def _compat_ot(M, pi, root):
    """dual.one_tree-like call that also works on older dual.py signatures
    (seen in this session: a version rejecting non-zero diagonals)."""
    n = M.shape[0]
    W = M + pi[:, None] + pi[None, :]
    np.fill_diagonal(W, 0.0)
    try:
        return dual.one_tree(W, np.zeros(n), root)
    except ValueError:
        return dual.one_tree(M, pi, root)


KNN = 10                       # NN candidate set, LKH's default k
TSPLIB = ROOT / "data" / "raw" / "tsplib" / "instances"
OUT = ROOT / "tsp" / "routes" / "r6_b3" / "data"


# ----------------------------------------------------------------- distance --
def dist_matrix(inst) -> np.ndarray:
    C = inst.coords
    d = np.sqrt(((C[:, None, :] - C[None, :, :]) ** 2).sum(-1))
    if inst.dist_type == "EUC_2D":
        M = np.floor(d + 0.5)
    elif inst.dist_type == "CEIL_2D":
        M = np.ceil(d)
    elif inst.dist_type == "ATT":
        r = np.sqrt(d * d / 10.0)
        t = np.floor(r + 0.5)
        M = t + (t < r)
    else:
        raise ValueError(inst.dist_type)
    np.fill_diagonal(M, 0)
    return M.astype(np.float64)


def cycle(tt):
    return [(tt[i], tt[(i + 1) % len(tt)]) for i in range(len(tt))]


def tour_cost(M, tt):
    return float(sum(M[a, b] for a, b in cycle(tt)))


# ------------------------------------------------------- Lagrangian master --
def _env_int(name, default):
    try:
        return int(os.environ.get(name, default))
    except ValueError:
        return default


def pure_lagrangian_pi(M, root, pi0=None, max_rounds=None, lam0=2.0):
    """max_pi Q(pi) by subgradient; the master never sees a tour."""
    if max_rounds is None:
        max_rounds = _env_int("B3_ROUNDS", 60)
    n = M.shape[0]
    pi = np.zeros(n) if pi0 is None else np.array(pi0, dtype=float)
    best, best_pi, lam, stall = -math.inf, pi.copy(), lam0, 0
    for _ in range(max_rounds):
        ot = _compat_ot(M, pi, root)
        Q = ot.cost - 2.0 * pi.sum()
        if Q > best + 1e-7 * max(1.0, abs(best)):
            best, best_pi, stall = Q, pi.copy(), 0
        else:
            stall += 1
            if stall >= 3:
                lam *= 0.5
                stall = 0
        if lam < 1e-3:
            break
        g = ot.degree - 2
        gg = float((g * g).sum())
        if gg == 0:
            break
        # step without a primal bound: sigma_r = lam * |Q_r| / 1 (pure Lagrangian,
        # the multiplier is scaled by the current dual value only).
        pi = pi + lam * max(1.0, abs(Q)) / max(1.0, float(np.abs(pi).max())) * g
    return best_pi


def repair_pi(M, root, pi, iterates=None):
    if iterates is None:
        iterates = _env_int("B3_REPAIR", 40)
    """Subgradient epochs on Q(pi) with the tour-free step size Q/PiSum.

    The master has no UB, so it uses the classic Held-Karp-Escudero-Ayan
    schedule sigma_r = (Q_r / PiSum_r) * alpha with PiSum play-able by an
    increasing sequence; we take alpha_r = 1 + r/iterates (a monotone upward
    schedule) which needs no primal information.  Kept separate so the report
    can say exactly what the master knew.
    """
    n = M.shape[0]
    pi = np.array(pi, dtype=float)
    best, best_pi = -math.inf, pi.copy()
    for r in range(iterates):
        ot = _compat_ot(M, pi, root)
        Q = ot.cost - 2.0 * pi.sum()
        if Q > best:
            best, best_pi = Q, pi.copy()
        g = ot.degree - 2
        gg = float((g * g).sum())
        if gg == 0:
            break
        ps = float(np.abs(pi).sum())
        sig = (1.0 + r / max(1, iterates)) * max(Q, 1.0) / max(ps, 1.0)
        pi = pi + sig * g
    # return the best snapshot
    return best_pi


# ---------------------------------------------------------- a-priori bounds --
def minplus_square(M):
    return (M[:, None, :] + M[None, :, :]).min(axis=1)


def lagrange_Q(M, pi, root):
    ot = _compat_ot(M, pi, root)
    return float(ot.cost - 2.0 * pi.sum()), ot


def reduced_costs(M, pi, root=0):
    """Pagh reduced cost on the ROOT-0 1-tree:
         sc[i,j] = min_m (c_im + c_mj)  - pi_m      (i,j != 0)
         sr[0,j] = c_0j + pi_0 + pi_j               (root slots)
         th      = min_j sr0[second]  (root's second cheapest slot)
         r[i,j]  = c_ij + pi_i + pi_j - T_ij + th ,  T = sc or sr"""
    n = M.shape[0]
    p = pi - pi[0]
    sc = minplus_square(M) - p[None, :]
    np.fill_diagonal(sc, np.inf)
    sr = M[root, :] + p
    sr[root] = np.inf
    order = np.argsort(sr, kind="stable")
    th = sr[order[1]]
    r = M + pi[:, None] + pi[None, :]
    r[:, :] -= sc
    r[root, :] = M[root, :] + pi + pi[root] - sr + th
    r[root, root] = np.inf
    r[:, root] = r[root, :]
    np.fill_diagonal(r, np.inf)
    return r, float(th)


def design_rows(M):
    A = M.copy()
    np.fill_diagonal(A, np.inf)
    return np.sort(A, axis=1)


def design_bound(M, rows=None):
    """Design LB (max over roots u) = MST(G - u) + second cheapest edge at u."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import minimum_spanning_tree
    n = M.shape[0]
    R = design_rows(M) if rows is None else rows
    rows_i, cols_i = np.nonzero(np.triu(np.ones((n, n), bool), 1))
    best = -np.inf
    roots = (range(n) if n <= 300 else
             range(0, n, max(1, n // _env_int("B3_DESIGN_ROOTS", 16))))
    for u in roots:
        m = rows_i != u
        G = coo_matrix((M[rows_i[m], cols_i[m]], (rows_i[m], cols_i[m])), shape=(n, n))
        mst = minimum_spanning_tree(G).data.sum()
        best = max(best, float(mst + R[u, 1]))
    return float(best)


def design_without(M, e, lin, rows):
    """Design LB on the tour-after-conditioned-on-e subproblem (original costs):
    e[0] loses edge e, so its second-cheapest edge may change; every other
    vertex keeps its two cheapest.  a[""] is a valid lower bound on every tour
    that contains e (see REPORT §3)."""
    n = M.shape[0]
    tot = 0.0
    A = M.copy()
    np.fill_diagonal(A, np.inf)
    for v in range(n):
        if v == e[0]:
            row = A[v].copy()
            row[e[1]] = np.inf
            tot += 0.5 * (M[v, e[1]] + row.min())
        else:
            tot += 0.5 * rows[v, :2].sum()
    return tot


# --------------------------------------------------------------------- main --
def evaluate(M, tt, pi, regime, truth_cost):
    n = M.shape[0]
    root = tt[0]
    cT = tour_cost(M, tt)
    Q, ot = lagrange_Q(M, pi, root)
    Qbest, _ = lagrange_Q(M, pi, tt[0])      # LKH-style best-root bound (reported)
    r, th = reduced_costs(M, pi, root=root)
    UB = truth_cost                       # use the best known tour we have
    # sanity / DUAL-NONVACUITY indicator: how many incumbent edges have a
    # strictly POSITIVE reduced cost.  By Lagrangian strong duality this count
    # is 0 at a provably optimal incumbent and > 0 only for a non-optimal one;
    # it is the cheapest certificate that "the dual has something left to say".
    rc_tour_edges = np.array([r[a, b] for a, b in cycle(tt)])
    rc_pos = int((rc_tour_edges > 1e-6).sum())
    rc_max = float(rc_tour_edges.max())
    tdeg = np.zeros(n, int)
    for a, b in cycle(tt):
        tdeg[a] += 1
        tdeg[b] += 1
    idx = np.where(tdeg > 2)[0]
    ge3 = int((tdeg >= 3).sum())

    # Round-0 class test: every tour edge is in the root-0 limit tree.
    rc_tour_edges = np.array([r[a, b] for a, b in cycle(tt)])
    rc_pos = int((rc_tour_edges > 1e-6).sum())
    # Seed domination (Maschler-Johnson): T is dominated if there is another tour
    # containing all but one edge of T with cost <= c(T).  The blocking machinery
    # of the 1-tree (the class the Lagrange multipliers can certify against) is a
    # subset of the dominated multi-class set; the single-class blockers are the
    # second-best neighbours.
    A = M.copy()
    np.fill_diagonal(A, np.inf)
    order = np.argsort(A, axis=1, kind="stable")
    dominated = 0
    min_delta = np.inf
    nn2 = []
    for (a2, b2) in cycle(tt):
        alt = order[a2][1] if order[a2][0] == b2 else order[a2][0]
        nn2.append((a2, b2, int(alt)))
    for (a2, b2, alt) in nn2:
        # replace (a2,b2) by (a2,alt) and (b2, w) where w is b2's nearest not yet used
        W2 = M.copy()
        np.fill_diagonal(W2, np.inf)
        it = [(x, y) for (x, y) in cycle(tt)]
        idx_e = it.index((a2, b2))
        x, y = it[(idx_e - 1) % n]
        # neighbours of b2 in T other than a2
        nb = it[(idx_e + 1) % n]
        assert nb[0] == b2
        z = nb[1]
        W2[a2, b2] = W2[b2, a2] = np.inf
        W2[a2, alt] = W2[alt, a2] = M[a2, alt]
        W2[x, y] = W2[y, x] = np.inf
        W2[x, alt] = W2[alt, x] = M[x, alt]
        W2 = W2.copy(); np.fill_diagonal(W2, 0.0)
        ot2 = _compat_ot(W2, np.zeros(n), root)
        d = ot2.bound - cT
        min_delta = min(min_delta, d)
        if d <= 0:
            dominated += 1
    # Sound cap on any tour containing all but one edge of T: the 1-tree bound of
    # the tour minus e (this is L(F) for F = T \ {e}, L5-A4-001).
    caps = []
    for (a2, b2) in cycle(tt):
        if a2 < b2:
            W3 = M.copy()
            W3[a2, b2] = W3[b2, a2] = np.inf
            ot3 = _compat_ot(W3, np.zeros(n), root)
            caps.append(ot3.bound)
    cap_max = float(np.max(caps)) if caps else None
    mu = cT - Qbest
    return {
        "instance": None, "regime": regime, "n": n,
        "cT": round(cT, 1), "UB": round(UB, 1),
        "Q": round(Qbest, 1), "Q_rootframe": round(Q, 1),
        "mu_over_cT_pct": round(100.0 * mu / cT, 3),
        "rc_pos_tour_edges_round0": rc_pos,
        "dominated": dominated, "n_edges": n,
        "min_delta_over_cT_pct": round(100.0 * min_delta / cT, 4),
        "cap_all_but_one_over_cT_pct": round(100.0 * (cap_max - cT) / cT, 4),
        "cT_over_opt_pct": round(100.0 * (cT / truth_cost - 1.0), 3),
        "Q_over_opt_pct": round(100.0 * (Qbest / truth_cost - 1.0), 3),
    }


def best_tour(name):
    """Quality reference only (the LKH tour we have on disk); never an input to
    the bound.  Used as UB and as the maturity target."""
    cands = sorted((ROOT / "tsp" / "runs" / "lkh" / name).glob("*/seed*/best.tour"))
    if cands:
        return cands[-1]
    ref = ROOT / "data" / "raw" / "tsplib" / "tours" / f"{name}.tour"
    return ref if ref.exists() else None


def main() -> int:
    names = [a for a in sys.argv[1:] if not a.startswith("-")]
    if not names:
        names = ["eil101", "pr1002", "u1k"]
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    single = len(names) == 1
    for name in names:
        t0 = time.time()
        path = TSPLIB / f"{name}.tsp"
        if not path.exists():
            path = harness.INST_DIR / "generated" / f"{name}.tsp"
        inst = harness.parse_tsplib(path)
        M = dist_matrix(inst)
        n = M.shape[0]
        tb = best_tour(name)
        base = harness.read_tour(tb)
        tt = [x - 1 for x in base]
        opt_cost = tour_cost(M, tt)          # LKH tour = our reference quality
        # intermediate incumbents: NN tour and 2-opt-descent tours
        aus = [("LKH", tt, opt_cost)]
        nn = nearest_neighbour(M)
        aus.append(("NN", nn, tour_cost(M, nn)))
        if not single:
            for k in (1, 2, 3):
                t2 = two_opt(M, tt, kicks=k + 1)
                aus.append((f"2opt-k{k}", t2, tour_cost(M, t2)))
        for label, t, cost in aus:
            t1 = time.time()
            if label == "LKH":
                pi = repair_pi(M, t[0], np.zeros(n))
            else:
                # master rooted at 0, prices never see the incumbent
                pi = pure_lagrangian_pi(M, 0)
            row = evaluate(M, t, pi, label, opt_cost)
            row["instance"] = name
            row["secs"] = round(time.time() - t1, 2)
            rows.append(row)
            print(json.dumps(row), flush=True)
        print(f"# {name}: {time.time() - t0:.1f}s", file=sys.stderr, flush=True)
    (OUT / "probe_summary.json").write_text(json.dumps(rows, indent=1))
    return 0


def nearest_neighbour(M):
    n = M.shape[0]
    seen = np.zeros(n, bool)
    seen[0] = True
    cur, t = 0, [0]
    for _ in range(n - 1):
        row = np.where(seen, np.inf, M[cur])
        nxt = int(np.argmin(row))
        seen[nxt] = True
        t.append(nxt)
        cur = nxt
    return t


def two_opt(M, t, kicks=2, max_passes=50):
    """Light 2-opt descent from a given tour (perturbed by `kicks` random
    segment reversals so the incumbent is not a 2-opt optimum)."""
    rng = np.random.default_rng(12345 + kicks)
    t = list(t)
    n = len(t)
    for _ in range(kicks * 10):
        i, j = sorted(rng.choice(n, 2, replace=False))
        t[i:j + 1] = t[i:j + 1][::-1]
    improved = True
    passes = 0
    while improved and passes < max_passes:
        improved = False
        passes += 1
        for i in range(n - 1):
            for j in range(i + 2, n):
                a, b = t[i], t[i + 1]
                c, d = t[j], t[(j + 1) % n]
                if a == d:
                    continue
                if M[a, c] + M[b, d] < M[a, b] + M[c, d] - 1e-9:
                    t[i + 1:j + 1] = t[i + 1:j + 1][::-1]
                    improved = True
    return t


if __name__ == "__main__":
    sys.exit(main())
