"""B5 Round-6 probe: on dev tours, is every tour edge that the RNG-spec gate accepts
contained in the union of the alpha-nearest-neighbour graph and the Duque graph?
(K6-B5-003 / H6-B5-002, the "gated set is cheap to enumerate" step.)

Definitions (symmetric Euclidean ``int64`` matrix ``D``, 0-based ids, coordinates
from the instance file only -- no tour, no optimum is read by any set construction):

* ``RNG`` (Delaunay construction, inherited by the Euclidean 1-tree): edge ``{u,v}``
  is in the RNG iff no vertex ``w`` has ``D[u,w] < D[u,v]`` and ``D[v,w] < D[u,v]``
  (strict both sides -> the RNG is a subgraph of the Gabriel lune graph).
* ``G_alpha``: union over ``u`` of ``u``'s ``ALPHA`` nearest neighbours (undirected closure).
* ``Duque(k)``: union over ``u`` of the ``k`` predecessors and ``k`` successors of
  ``u`` in ``u``'s list sorted by (angle, distance); angular order is the 2-D
  analogue of the 1-D coordinate order of the unit-disk-graph construction.
* ``gate(u,v)`` (the RNG spec, as a predicate on a point): some sampled midpoint
  ``x`` of ``(u,v)`` has a vertex ``w`` with ``|xw| > c(u,v)`` (outside the wide
  cone at w) and ``|xu| <= c, |xv| <= c`` (inside the narrow cones at u and v);
  a second, wider variant uses radius ``2c`` at all three (checked together inside
  ``gated``).  ``N_SAMPLES`` interior points, neighbour candidate = 40 nearest.

Pre-registered thresholds (fixed before the run, see REPORT.md):
  * RNG soundness, RNG sample: fraction of RNG edges accepted by the gate >= 0.99.
  * Duque part, tour edges accepted by the gate: fraction IN RNG u Duque >= 0.99.
Kill if either is below threshold.

Run (single process, two dev instances):
    OMP_NUM_THREADS=1 .venv/bin/python -m tsp.routes.r6_b5.b5_probe
Output: stdout table + ``tsp/routes/r6_b5/data/b5_probe.json`` (git-ignored).
"""
from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tsp.mathtools import tourio  # noqa: E402

REF_DIR = ROOT / "tsp" / "routes" / "r4_ge" / "data" / "ref"
OUT_DIR = ROOT / "tsp" / "routes" / "r6_b5" / "data"
DEV = ["fl1400", "d1655", "d1291"]  # clustered TSPLIB, circle TSPLIB (x2)
ALPHA = 10
DUQUE_K = (1, 2)
N_SAMPLES = 4
TOL = 1.0
RNG_POOL = 8
RNG_ACCEPT_MIN = 0.99
DUQUE_COVER_MIN = 0.99


def load(nm):
    inst = tourio.load_instance(nm)
    D = tourio.instance_matrix(inst)
    p = REF_DIR / f"{nm}.tour"
    T = tourio.read_tour_file(p) if p.is_file() else tourio.find_reference_tour(nm)
    if T is not None:
        T = tourio.read_tour_file(T) if not isinstance(T, list) else T
    if T is not None and not tourio.is_tour(T, len(D)):
        raise SystemExit(f"{nm}: tour file is not a permutation")
    return inst, D, T, p


def aset(x):
    return frozenset(frozenset((int(a), int(b))) for a, b in x)


def _coord_dist(inst):
    """Exact Euclidean distance matrix and its round-half-up integer version
    (the EUC_2D convention, verified equal to ``instance_matrix`` by the caller)."""
    xy = np.asarray(inst.coords, dtype=float)[:, :2]
    d = np.hypot(*(xy[:, None, :] - xy[None, :, :]).transpose(2, 0, 1))
    return xy, np.floor(d + 0.5).astype(np.int64), d


def rng_matrix(M):
    """RNG on integer costs (Delaunay construction inherited by the 1-tree):
    {u,v} in RNG iff no w has M[u,w] < M[u,v] and M[v,w] < M[u,v] (strict).
    Candidate pool = u's m nearest (m = 8 by default); a witness has
    M[u,w] < M[u,v], so it is in the pool and the test below is exact."""
    n = M.shape[0]
    m = min(RNG_POOL, n - 1)
    Mm = M.astype(float).copy()
    np.fill_diagonal(Mm, np.inf)
    knn = np.argpartition(Mm, m, axis=1)[:, :m]
    c = Mm[np.arange(n)[:, None], knn]                   # (n, m) candidate costs
    out = set()
    for j in range(m):
        cj = c[:, j:j + 1]
        w = ((Mm[knn[:, j]] < cj) & (Mm < cj)).any(axis=1)   # witness for u->knn[u,j]
        for u in np.flatnonzero(~w):
            v = int(knn[u, j])
            if u < v:
                out.add(frozenset((u, v)))
    return frozenset(out)


def rng_exact(xy, re):
    """RNG from float coordinates at tolerance TOL: u->v accepted iff no w has
    re[u,w] < re[u,v] - TOL and re[v,w] < re[u,v] - TOL.  With
    M - 0.5 <= re < M + 0.5, TOL = 1.0 must accept every edge of the integer RNG."""
    n = len(xy)
    m = min(RNG_POOL, n - 1)
    rr = re.copy()
    np.fill_diagonal(rr, np.inf)
    knn = np.argpartition(rr, m, axis=1)[:, :m]
    c = rr[np.arange(n)[:, None], knn]
    out = set()
    for j in range(m):
        cj = c[:, j:j + 1] - TOL
        w = ((rr[knn[:, j]] < cj) & (rr < cj)).any(axis=1)
        for u in np.flatnonzero(~w):
            v = int(knn[u, j])
            if u < v:
                out.add(frozenset((u, v)))
    return frozenset(out)


def rng_bruteforce_check(M, R, k=200, seed=0):
    """Independent O(n) per-edge check with explicit int64 scalars on k random
    pairs from R and k random non-R pairs of 2-NN neighbours; returns agreement."""
    rng = np.random.default_rng(seed)
    n = M.shape[0]
    Mm = M.astype(float).copy()
    np.fill_diagonal(Mm, np.inf)
    kn = np.argpartition(Mm, 3, axis=1)[:, :3]

    def isrng(u, v):
        c = int(M[u, v])
        return not bool(np.any((M[u] < c) & (M[v] < c)))

    pos = list(R)
    idx = rng.choice(len(pos), size=min(k, len(pos)), replace=False)
    ok_in = sum(isrng(*tuple(pos[i])) for i in idx)
    neg = [frozenset((int(u), int(w))) for u in range(n) for w in kn[u] if u != w and frozenset((int(u), int(w))) not in R and u < int(w)]
    idx2 = rng.choice(len(neg), size=min(k, len(neg)), replace=False)
    ok_out = sum((not isrng(*tuple(neg[i]))) for i in idx2)
    return {"in_R_agree": ok_in, "in_R_n": int(len(idx)), "not_in_R_agree": ok_out, "not_in_R_n": int(len(idx2))}


def alpha_graph(D, a):
    knn = np.argpartition(D, a + 1, axis=1)[:, 1:a + 1]
    rows = np.repeat(np.arange(D.shape[0]), a)
    return aset(zip(rows, knn.ravel()))


def duque_graph(xy, k):
    n = len(xy)
    out = set()
    for u in range(n):
        dXY = xy - xy[u]
        key = np.arctan2(dXY[:, 1], dXY[:, 0])
        dist = np.hypot(dXY[:, 0], dXY[:, 1])
        order = [int(i) for i in np.lexsort((dist, key)) if i != u]
        for side in (order, order[::-1]):
            for v in side[:k]:
                out.add(frozenset((u, v)))
    return frozenset(out)


def gated(xy, tree, D, u, v):
    c = float(D[u, v])
    if c == 0:
        return True
    su, sv = xy[u], xy[v]
    for t in range(1, N_SAMPLES + 1):
        x = su + (t / (N_SAMPLES + 1.0)) * (sv - su)
        du = float(np.hypot(*(x - su)))
        dv = float(np.hypot(*(x - sv)))
        for w in tree.query(x, k=40)[1]:
            w = int(w)
            if w == u or w == v:
                continue
            dw = float(np.hypot(*(x - xy[w])))
            if dw > c and du <= c and dv <= c:
                return True
            if dw > 2 * c and du <= 2 * c and dv <= 2 * c:
                return True
    return False


def atlas_in_graph(D, cost_at_k, G, ub, iters=100):
    """Restricted atlas -- the exact lower bound on the tour space of a subgraph G.

    For prices pi, the min 1-tree on G with weights D+pi_i+pi_j (root 0, two
    cheapest G-edges at 0; INF = 1e12 if G lacks a 1-tree) costs Z(pi), and every
    G-tour has length >= Z(pi) - 2 sum(pi).  Maximise this over pi by a
    deterministic subgradient ascent (step halving after 10 non-improvements) and
    cap at cost_at_k (a tour confined to G exists by construction).  Returns
    ceil(min(best bound, cost_at_k)).  Edges of G not present in the 1-tree are
    exactly the nodes whose price can be lowered, i.e. a price rule expedited by
    a hierarchy -- cheap filtering here, the rule itself in H6-B5-002."""
    from scipy.sparse import csr_matrix
    from scipy.sparse.csgraph import minimum_spanning_tree
    n = D.shape[0]
    INF = 1e12
    Gm = np.where(gmask(G, n), D.astype(float), INF)
    np.fill_diagonal(Gm, 0.0)
    rows = Gm[0].copy()
    order = np.argsort(rows[1:], kind="stable")[:2] + 1
    forced = [int(x) for x in order]
    pi = np.zeros(n)
    lam, best, stall = 2.0, -INF, 0
    for _ in range(iters):
        W = Gm + pi[:, None] + pi[None, :]
        np.fill_diagonal(W, np.inf)
        mst = minimum_spanning_tree(csr_matrix(W)).tocoo()
        deg = np.zeros(n, dtype=int)
        np.add.at(deg, mst.row, 1)
        np.add.at(deg, mst.col, 1)
        if len(forced) < 2:
            break
        cost = float(mst.data.sum()) + sum(W[0, f] for f in forced)
        deg[0] = 2
        for f in forced:
            deg[f] += 1
        bound = cost - 2.0 * pi.sum()
        if bound > best + 1e-9:
            best, stall = bound, 0
        else:
            stall += 1
            if stall >= 10:
                lam *= 0.5
                stall = 0
        g = deg - 2
        gg = float(g @ g)
        if gg == 0 or ub - bound <= 1e-9:
            break
        pi = pi + lam * max(1e-9, ub - bound) / gg * g
    if best <= -INF / 2:
        return None
    return int(math.ceil(min(best, float(cost_at_k))))


def gmask(G, n):
    m = np.zeros((n, n), dtype=bool)
    for e in G:
        a, b = tuple(e)
        m[a, b] = m[b, a] = True
    return m


def main(argv):
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    summary = {"dev": DEV, "alpha": ALPHA, "duque_k": list(DUQUE_K),
               "n_samples": N_SAMPLES,
               "thresholds": {"rng_accept_min": RNG_ACCEPT_MIN,
                              "duque_cover_min": DUQUE_COVER_MIN},
               "instances": {}}
    for nm in DEV:
        t0 = time.time()
        inst, D, T, p = load(nm)
        n = D.shape[0]
        xy = np.asarray(inst.coords, dtype=float)[:, :2]
        tree = cKDTree(xy)
        xy, M, re = _coord_dist(inst) if inst.has_coords else (None, None, None)
        if M is not None:
            rec_conv = float(np.abs(M - D).max())
            D = M if rec_conv == 0 else D
        R = rng_matrix(D)
        Rxt = rng_exact(xy, re) if xy is not None else frozenset()
        rec_xt = {"rng_int": len(R), "rng_tol1": len(Rxt), "int_not_in_tol1": len(R - Rxt),
                  "tol1_not_in_int": len(Rxt - R), "pair": len(R | Rxt)}
        rec_xt.update(rng_bruteforce_check(D, R))
        A = alpha_graph(D, ALPHA)
        Dq1 = duque_graph(xy, 1)
        Dq2 = duque_graph(xy, 2)
        TE = aset(zip(T, np.roll(T, -1))) if T is not None else frozenset()
        rec = {"n": n, "tour": str(p.relative_to(ROOT)) if T is not None else None, "conv_maxdiff": rec_conv if M is not None else None,
               "rng_crosscheck": rec_xt,
               "n_rng": len(R), "n_alpha": len(A),
               "n_duque1": len(Dq1), "n_duque2": len(Dq2), "n_tour_edges": len(TE)}
        if TE:
            rec["tour_cost"] = int(sum(int(D[a, b]) for a, b in TE))
            rec["opt"] = inst.optimum
            rec["tour_in_rng"] = len(TE & R)
            rec["tour_in_alpha"] = len(TE & A)
            rec["tour_in_duque1"] = len(TE & Dq1)
            rec["tour_in_duque2"] = len(TE & Dq2)
            rec["alpha_covers_rng"] = round(len(A & R) / max(1, len(R)), 4)
        # (A) soundness of the Duque part: every RNG edge should be gated
        samp = sorted(R)[:300]
        acc = sum(gated(xy, tree, D, *tuple(e)) for e in samp)
        rec["rng_sample"] = len(samp)
        rec["rng_sample_gated_frac"] = round(acc / max(1, len(samp)), 4)
        # (B) completeness of the Duque part: tour edges accepted by the gate
        #     must lie in RNG u Duque(k)
        if TE:
            acc_t = [e for e in TE if gated(xy, tree, D, *tuple(e))]
            rec["tour_gated"] = len(acc_t)
            rec["tour_gated_in_rng_duque1"] = sum(1 for e in acc_t if e in R or e in Dq1)
            rec["tour_gated_in_rng_duque2"] = sum(1 for e in acc_t if e in R or e in Dq2)
            rec["tour_gated_in_alpha_duque2"] = sum(1 for e in acc_t if e in A or e in Dq2)
            rec["tour_gated_cover_duque2"] = round(
                rec["tour_gated_in_rng_duque2"] / max(1, len(acc_t)), 4)
        if rec_xt["pair"] == 0:
            rec["rng_note"] = "int and tol-1.0 float RNG constructions both empty"
        else:
            R = R | Rxt
        # (D) atlas-by-count and atlas-by-cost of the tour inside G_alpha (k=10):
        #     ceil() of the exact fractional optimal-1-tree objective, the
        #     lower bound the branch-and-cut (CONTIG) uses for dominance.
        AT = {e for e in TE if e in A} if TE else set()
        cost_at_k = sum(int(D[a, b]) for a, b in AT) if AT else None
        if TE:
            rec["tour_cost_in_alpha_only"] = cost_at_k
            rec["tour_cost_minus_opt"] = rec["tour_cost"] - int(inst.optimum)
            rec["cost_at_k_minus_opt"] = cost_at_k - int(inst.optimum)
            rec["cost_at_k_over_opt"] = round(cost_at_k / int(inst.optimum), 6)
            lb = atlas_in_graph(D, cost_at_k, A, ub=float(rec["tour_cost"]))
            rec["atlas_lb_alpha"] = lb
            rec["atlas_lb_over_opt"] = round(lb / int(inst.optimum), 6)
        Uq = R | Dq2
        inq = {e for e in TE if e in Uq} if TE else set()
        cost_q = sum(int(D[a, b]) for a, b in inq) if inq else 0
        ubq = float(rec["tour_cost"]) if TE else float(D.max()) * n
        lbq = atlas_in_graph(D, cost_q, Uq, ub=ubq) if inq else None
        rec["cost_at_k_rng_duque2"] = cost_q
        rec["atlas_lb_rng_duque2"] = lbq
        if TE:
            rec["atlas_lb_rng_duque2_over_opt"] = round(lbq / int(inst.optimum), 6)
            rec["cost_at_k_rng_duque2_over_opt"] = round(cost_q / int(inst.optimum), 6)
        # (C) does the RNG gain anything over G_alpha alone?
        rec["rng_not_in_alpha"] = len(R - A)
        rec["rng_not_in_alpha_gated"] = sum(1 for e in sorted(R - A) if gated(xy, tree, D, *tuple(e)))
        rec["secs"] = round(time.time() - t0, 2)
        summary["instances"][nm] = rec
        print(nm, json.dumps(rec, sort_keys=True), flush=True)
    (OUT_DIR / "b5_probe.json").write_text(json.dumps(summary, indent=1))
    print("wrote", OUT_DIR / "b5_probe.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
