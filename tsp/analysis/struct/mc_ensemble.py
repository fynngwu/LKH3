"""M-C exact (A)-level ensemble statistics (EXT1-04, D-MC-001 §1).

Independent of ``tsp/mathtools/exact.py`` (which is untested): a self-contained
Held–Karp DP + tight-edge DFS enumerates

    NO(I, eps) = { undirected Hamiltonian tours T : c(T) <= L*(I) + eps }

exactly on integer distance matrices, and every statistic below is an exact
answer about the **uniform law (A) on OPT(I)** when ``eps = 0`` and the
enumeration was not truncated.

Statistics
----------
* ``m`` = |OPT(I)| (undirected); p_e = f_e / m; universal / uncertain / zero edges.
* self-check E|T1 ∩ T2| = Σ_e p_e²  (computed two ways: from p_e, and by direct
  averaging over enumerated *pairs*, plus the DFS pair count).
* edge-indicator correlations Cov(p_e, p_f) and the phi coefficient, reported as
  distribution summaries + the most correlated / anti-correlated pairs.
* entropy gap Δ = H_marg − ln m ≥ 0 with H_marg = Σ_e h2(p_e).
* p_e = 0 fraction of tour edges: edges that appear in *some* tour of the set
  but in no optimal tour (unless eps = 0, where it is 0 by construction).

Families: uniform, clustered, grid, jittered-grid, convex, circle.  Instances
are produced in integer arithmetic by :func:`family_coords` (exact, no
floating-point ties beyond those designed by the family).

CLI::

    taskset -c 10 .venv/bin/python tsp/analysis/struct/mc_ensemble.py --n 6 12 --seeds 3 \
        --json research/routes/MC/artifacts/E-MC-003-exact-A.json
"""

from __future__ import annotations

import argparse
import itertools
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

# "grid"/"att532"-style families are the only ones with EXACT optimal-tour
# multiplicity among round-integer Euclidean instances, because ties require
# irrational-free coincidences (rectangular cells, equal spacings).  The
# uniform/clustered/convex/circle families are generically unique at eps=0;
# their (A)-ensemble content appears only in the eps>0 band.
FAMILIES = ("uniform", "clustered", "grid", "jittered_grid", "convex", "circle", "tie_rich")


# ---------------------------------------------------------------------------
# instance families (integer coordinates)
# ---------------------------------------------------------------------------

def family_coords(family: str, n: int, seed: int) -> np.ndarray:
    rng = np.random.default_rng(10_000 * n + seed + 7919 * FAMILIES.index(family))
    if family == "uniform":
        return rng.integers(0, 1000, size=(n, 2))
    if family == "clustered":
        k = max(2, n // 4)
        centres = rng.integers(0, 1000, size=(k, 2))
        lab = rng.integers(0, k, size=n)
        off = rng.normal(0, 12, size=(n, 2))
        return np.rint(centres[lab] + off).astype(np.int64)
    if family == "grid":
        side = int(math.isqrt(n))
        xs = np.arange(side) * 100
        P = np.array([(x, y) for y in xs for x in xs], dtype=np.int64)
        return P
    if family == "jittered_grid":
        side = int(math.isqrt(n))
        xs = np.arange(side) * 100
        P = np.array([(x, y) for y in xs for x in xs], dtype=np.int64)
        j = rng.integers(-15, 16, size=P.shape)
        return P + j
    if family == "tie_rich":
        # GENUINELY 2-D tie-rich lattice patches (square / (d+1)x d / brick).
        # History: this family was called "att532" and was COLLINEAR at n <= 12
        # (a 38x14 grid truncated with P[:n] left every point in the first
        # column) — see E-MC-003 correction (c) and E-MC-006.  Rebuilt
        # 2026-12-02 from closed-form exact-tie constructions; measured
        # multiplicities: n=6 m=1, n=9 m=8, n=12 m=2, n=16 m=6 (seed selects
        # the variant; variants with m=1 are reported as such, not hidden).
        d = int(math.floor(math.sqrt(n)))
        variants = [
            [(100 * i, 100 * j) for j in range(d) for i in range(d)],
            [(100 * i, 100 * j) for j in range(d) for i in range(d + 1)],
            [(100 * x + (50 if x % 2 else 0), 100 * y)
             for x in range(d) for y in range(d + 1)],
        ]
        exact = [v for v in variants if len(v) == n]
        if not exact:
            # no closed-form patch of exactly n points: cut the smallest
            # variant that has at least n points, keeping >= 2 columns.
            bigger = [v for v in variants if len(v) >= n]
            exact = [bigger[0][:n]] if bigger else []
        if not exact:
            # fall back to a 2-column lattice of exactly n points
            ncols = 2
            rows = int(math.ceil(n / ncols))
            exact = [[(100 * x, 100 * y) for x in range(ncols)
                      for y in range(rows)][:n]]
        P = np.array(exact[(seed - 1) % len(exact)], dtype=np.int64)
        assert len(P) == n, (family, n, len(P))
        return P
    if family in ("convex", "circle"):
        # integer points on a big circle: strictly convex position, exactly
        # symmetric distances for the circle family.
        ang = 2 * np.pi * np.arange(n) / n + 0.37 * seed
        R = 100_000 if family == "circle" else 10_000
        P = np.rint(R + R * np.cos(ang)).astype(np.int64)
        Q = np.rint(R + R * np.sin(ang)).astype(np.int64)
        XY = np.stack([P, Q], axis=1)
        if family == "convex":
            # generic strictly convex point set (perturb so no two chords tie
            # by accident); still strictly convex (small perturbation, big R)
            XY = XY + rng.integers(-400, 401, size=XY.shape)
        dedupe = len({tuple(r) for r in XY}) == n
        if not dedupe:                       # keep the contract: n distinct points
            XY = XY + np.arange(n)[:, None] * np.array([0, 1])
        return XY
    raise ValueError(family)


def distance_matrix(P: np.ndarray) -> np.ndarray:
    """Rounded integer Euclidean distance matrix (quantisation delta = 0.5)."""
    D = np.hypot(P[:, None, 0] - P[None, :, 0], P[:, None, 1] - P[None, :, 1])
    return np.rint(D).astype(np.int64)


# ---------------------------------------------------------------------------
# exact enumeration (own implementation; validated against brute force below)
# ---------------------------------------------------------------------------

INF = 1 << 60


def _towards(n: int, mask: int) -> list:
    """Vertices 1..n-1 present in `mask` (bit (q-1) set <=> q in mask)."""
    out = []
    m = mask
    while m:
        low = m & -m
        out.append(low.bit_length())     # low = 2^(q-1)  =>  bit_length = q
        m ^= low
    return out


def _completion(D: np.ndarray):
    """g[j, mask] = min cost of a path from 0 visiting exactly {0}+mask, ending at j.

    ``mask`` ranges over subsets of {1..n-1} and must contain j; g[j, mask] is
    -1 otherwise.  Then L* = min_j g[j, full] + D[j, 0].  (This table is used
    both as the optimality certificate and, during DFS, to prune: from state
    (mask, last) no completion is cheaper than g[last, mask] + (cost above).)
    """
    n = D.shape[0]
    k = n - 1
    K = 1 << k
    g = np.full((n, K), -1, dtype=np.int64)
    for j in range(1, n):
        g[j, 1 << (j - 1)] = D[0, j]
    for mask in range(K):
        for j in _towards(n, mask):
            v = int(g[j, mask])
            if v < 0:
                continue
            base = v
            for q in range(1, n):
                bit = 1 << (q - 1)
                if mask & bit:
                    continue
                nm = mask | bit
                cand = base + int(D[j, q])
                if g[q, nm] < 0 or cand < g[q, nm]:
                    g[q, nm] = cand
    return g


def enumerate_band(D: np.ndarray, eps: int = 0, cap: int = 4_000_000):
    """All undirected tours with c <= L* + eps.  Returns (opt, tours, truncated).

    ``tours`` are tuples of vertices starting at 0, canonical (each undirected
    tour exactly once, orientation = lexicographically smaller).

    Pruning is exact B&B: at state (mask, path-cost c, last) the cheapest
    completion is >= c + h(mask, last) where h is a stored forward DP over the
    *remaining* set, so no tour within L*+eps is cut off.  (An earlier version
    used a backward table indexed by a mask that must be *disjoint* from the
    current vertex; that recurrence is undefined in that case — it needs
    f[j][mask] = min_q D[j][q] + f[q][mask without q], which is the *forward*
    DP.  Using the wrong direction silently dropped every tour.)
    """
    D = np.asarray(D, dtype=np.int64)
    n = D.shape[0]
    k = n - 1
    K = 1 << k
    g = _completion(D)                       # g[j, mask]: forward, j in mask
    opt = min(int(g[j, K - 1]) + int(D[j, 0]) for j in range(1, n) if g[j, K - 1] >= 0)
    limit = opt + eps
    rem_full = (1 << k) - 1

    # h[last, rest] = cheapest completion of a path that is at `last` and must
    # still visit exactly the vertices of `rest` (rest disjoint from last).
    h = np.full((n, K), INF, dtype=np.int64)
    for j in range(n):
        h[j, 0] = D[j, 0]
    for rest in range(1, K):
        for j in range(n):
            if j >= 1 and (rest >> (j - 1)) & 1:
                continue
            best = INF
            for q in _towards(n, rest):
                v = int(D[j, q]) + int(h[q, rest ^ (1 << (q - 1))])
                if v < best:
                    best = v
            h[j, rest] = best

    out = []
    state = {"trunc": False}

    def rec(rest, first, last, path, cost):
        if cost + int(h[last, rest]) > limit:
            return
        if rest == 0:
            # Every undirected tour is emitted exactly twice: once with
            # first < last and once with first > last.  Keep only one
            # orientation, otherwise p_e is halved and the identity
            # E|T1∩T2| = Σ p_e² fails by a factor 4 (observed 2026-12-02).
            if first < last:
                out.append(tuple(path))
                if len(out) > cap:
                    state["trunc"] = True
            return
        for q in _towards(n, rest):
            path.append(q)
            rec(rest ^ (1 << (q - 1)), first, q, path, cost + int(D[last, q]))
            path.pop()
            if state["trunc"]:
                return

    for j in range(1, n):
        if int(D[0, j]) + int(h[j, rem_full ^ (1 << (j - 1))]) <= limit:
            rec(rem_full ^ (1 << (j - 1)), j, j, [0, j], int(D[0, j]))
        if state["trunc"]:
            break
    # Canonical form: the DFS emits each undirected tour exactly once, but in an
    # arbitrary orientation.  Normalise to the lexicographically smaller of the
    # two orientations (0 first, then min(t[1], t[n-1]), then min(t[2], t[n-2]),
    # ...).  Applying min(t, reversed) would be wrong: the DFS orientation is
    # not guaranteed to equal t, and min() is not a valid reversal key unless
    # t[1] < t[n-1].  (This exact bug produced "opt = INF, m = 0" in the first
    # selftest run.)
    uniq = sorted({_canon(t) for t in out})
    return opt, uniq, state["trunc"]


def _canon(t):
    t = tuple(t)
    rev = (t[0],) + tuple(reversed(t[1:]))
    for a, b in zip(t, rev):
        if a != b:
            return t if a < b else rev
    return t


def edge_keys(tour):
    n = len(tour)
    return [tuple(sorted((tour[i], tour[(i + 1) % n]))) for i in range(n)]


def brute_force_counts(D: np.ndarray, eps: int = 0):
    """Reference: enumerate all (n-1)! directed tours.  Only for n <= 9."""
    n = D.shape[0]
    best = INF
    costs = []
    for p in itertools.permutations(range(1, n)):
        q = (0,) + p
        c = sum(int(D[q[i], q[(i + 1) % n]]) for i in range(n))
        costs.append(c)
        if c < best:
            best = c
    return best, sum(1 for c in costs if c <= best + eps) // 2


# ---------------------------------------------------------------------------
# statistics
# ---------------------------------------------------------------------------

def pi_tours(p):
    return np.asarray(p, dtype=float)


def h2(p):
    p = np.asarray(p, dtype=float)
    out = np.zeros_like(p)
    pos = (p > 0) & (p < 1)
    out[pos] = -(p[pos] * np.log(p[pos]) + (1 - p[pos]) * np.log(1 - p[pos]))
    return out


def ensemble_stats(n: int, tours, opt: int, p_opt0=None) -> dict:
    """Exact (A)-statistics for the set of tours given.

    ``p_opt0`` (optional): int array of edge indices that occur in at least one
    *optimal* tour.  When given, the statistics report how many edge-occurrences
    of the given set fall on edges outside OPT (the "p_e = 0" bias), which is
    only meaningful for eps > 0.
    """
    m = len(tours)
    E = n * (n - 1) // 2
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    idx = {e: i for i, e in enumerate(pairs)}
    F = np.zeros(E, dtype=np.int64)
    T = np.zeros((m, E), dtype=np.float32)
    for a, t in enumerate(tours):
        for e in edge_keys(t):
            F[idx[e]] += 1
            T[a, idx[e]] = 1.0
    p = F / m
    sp2 = float(np.sum(p * p))
    # direct pair-average (cheap when m small; sampled when m large)
    if m <= 1500:
        # NOTE: T@T.T is m×m and, raveled, has row-major indexing (a,b) -> a*m+b,
        # NOT column-major -> b*m+a.  The first version mixed the two, so the
        # "pair mean" was nonsense (it mixed self-overlaps n with pairs) and the
        # E|T1∩T2| = Σp_e² self-check fired on every row (2026-12-02).
        Tf = T.astype(np.float64)
        G = (Tf @ Tf.T).ravel()
        ii, jj = np.triu_indices(m, 1)
        ov = G[ii * m + jj] if m > 1 else np.array([0.0])
        pair_mean = float(ov.mean()) if m > 1 else 0.0
        pair_note = "exact over all C(m,2) pairs"
    else:
        rng = np.random.default_rng(1)
        ii = rng.integers(0, m, 200_000)
        jj = rng.integers(0, m, 200_000)
        keep = ii != jj
        pair_mean = float(np.mean(np.sum(T[ii[keep]] * T[jj[keep]], axis=1)))
        pair_note = "200k random pairs"
    # correlations between edge indicators
    inc = (F > 0) & (F < m)
    pi = p[inc]
    C = np.cov(T[:, inc], rowvar=False) if inc.sum() > 1 else np.zeros((1, 1))
    sd = np.sqrt(np.clip(pi * (1 - pi), 1e-300, None))
    with np.errstate(divide="ignore", invalid="ignore"):
        PHI = C / np.outer(sd, sd)
    iu = np.triu_indices(inc.sum(), 1)
    phi_vals = PHI[iu]
    phi_vals = phi_vals[np.isfinite(phi_vals)]
    Hmarg = float(h2(p).sum())
    lnm = math.log(m)
    # co-occurrence summary for the strongest pairs
    top = []
    if phi_vals.size:
        order = np.argsort(phi_vals)
        flat_i, flat_j = iu[0], iu[1]
        idxs = np.where(inc)[0]
        for name, sel in (("most_negative", order[:3]), ("most_positive", order[-3:][::-1])):
            for k in sel:
                a, b = idxs[flat_i[k]], idxs[flat_j[k]]
                top.append(dict(kind=name, e=pairs[a], f=pairs[b],
                                p_e=float(p[a]), p_f=float(p[b]),
                                p_ef=float((T[:, a] * T[:, b]).mean()),
                                phi=float(phi_vals[k])))
    # --- co-occurrence structure inside the optimal ensemble (measured) ---
    # For m = 2 the measured facts (checked on every m = 2 row of E-MC-003 and
    # by hand on clustered n=7 seed 1) are:
    #   * p_e = 1/2 on D := edges in exactly one of the two tours, p_e = 1 on
    #     the common edges, p_e = 0 elsewhere;
    #   * Var(1_e) = 1/4 on D, 0 on common edges;
    #   * |Cov(1_e,1_f)| = 1/4 for e ≠ f both in D (*), 0 if either is common;
    #   * Σ_{e,f} Cov = 0: the diagonal +|D|/4 is cancelled by the off-diagonal
    #     −|D|/4, so the i.i.d. identity E|T1∩T2| = Σ p_e² is off by
    #     −|D|/4 = −(symmetric difference)/8.  [(*) exact sign pattern not yet
    #     derived; recorded as an open item, NOT as a theorem.]
    # Overlap and Σp² are recorded as data (sum_p2, pair_mean_overlap); no
    # closed-form claim for m ≥ 3 is made here.
    co_id = dict(m2_holds=None)
    if m == 2:
        pf = p.astype(np.float64)
        dis = np.abs(pf - 0.5) < 1e-12
        ndis = int(dis.sum())
        Tf = T.astype(np.float64)
        nnz = np.where(F > 0)[0]
        Cemp = (Tf[:, nnz].T @ Tf[:, nnz]) / m - np.outer(pf[nnz], pf[nnz])
        off = Cemp - np.diag(np.diag(Cemp))
        dnn = dis[nnz]
        co_id = dict(
            m2_n_distinguishing_edges=ndis,
            m2_sum_p2=float(np.sum(pf ** 2)),
            m2_overlap=pair_mean,
            m2_overlap_minus_sump2=pair_mean - float(np.sum(pf ** 2)),
            m2_sum_cov=float(np.sum(Cemp)),
            m2_cov_abs_quarter_on_D=bool(np.allclose(np.abs(Cemp[np.ix_(dnn, dnn)]), 0.25)),
            m2_cov_zero_off_D=bool(off[np.ix_(~dnn, ~dnn)].size == 0
                                   or np.allclose(off[np.ix_(~dnn, ~dnn)], 0.0)),
        )
    return dict(
        m=m, n=n,
        p_sum=float(p.sum()),                     # = n exactly
        sum_p2=sp2,
        pair_mean_overlap=pair_mean,
        co_identity=co_id,
        pair_note=pair_note,
        n_universal=int((F == m).sum()),
        n_uncertain=int(inc.sum()),
        n_zero=int((F == 0).sum()),
        H_marg=Hmarg,
        ln_m=lnm,
        entropy_gap=Hmarg - lnm,
        phi_min=float(phi_vals.min()) if phi_vals.size else None,
        phi_max=float(phi_vals.max()) if phi_vals.size else None,
        phi_mean=float(phi_vals.mean()) if phi_vals.size else None,
        phi_abs_mean=float(np.abs(phi_vals).mean()) if phi_vals.size else None,
        phi_frac_negative=float((phi_vals < 0).mean()) if phi_vals.size else None,
        phi_top=top,
        # fraction of the eps-tour edges that lie in NO optimal tour: the
        # fraction of e with p_e = 0 *and* e used by some tour of the band.
        # Edge-level counts restricted to edges that some tour of THIS set uses.
        # (F counts pairs, not tour edges: an edge of the band is "unused by
        # the band" exactly when F = 0, since every tour edge has F >= 1.)
        n_edges_used=int((F > 0).sum()),
        n_band_edges=int(m * n),
        n_band_edges_in_no_opt_tour=int(
            sum(1 for a in range(m) for e in edge_keys(tours[a])
                if p_opt0 is not None and e not in p_opt0)),
        p_hist=_hist(p[p > 0]),
        gmean_p=(float(np.exp(np.mean(np.log(p[p > 0])))) if (p > 0).any() else None),
        tours_digest=[list(t) for t in tours[:20]] if m <= 20 else None,
    )


def _hist(p, bins=(0, .1, .25, .5, .75, .9, 1.0001)):
    h = np.histogram(p, bins=bins)[0] if p.size else np.zeros(len(bins) - 1)
    return [int(x) for x in h]


def zero_edge_fraction(n_opt_edges: int, stats_eps: dict) -> float:
    """Fraction of edges of the eps-ensemble that are in NO optimal tour."""
    return stats_eps["n_zero"] / max(1, n_opt_edges)


def analyze(D: np.ndarray, eps_list=(0,)) -> dict:
    n = D.shape[0]
    res = {}
    _, opt_tours, _ = enumerate_band(D, 0)
    p_opt0 = {tuple(sorted(e)) for t in opt_tours for e in edge_keys(t)}
    for eps in eps_list:
        opt, tours, trunc = enumerate_band(D, eps)
        st = ensemble_stats(n, tours, opt, p_opt0=p_opt0)
        st["opt"] = opt
        st["eps"] = eps
        st["truncated"] = trunc
        res[eps] = st
    return res


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def run_grid(ns, seeds, families, eps_list, json_path=None, absolute_eps=None):
    rows = []
    t0 = time.time()
    for fam in families:
        for n in ns:
            if fam in ("grid", "jittered_grid"):
                side = int(math.isqrt(n))
                if side * side != n:
                    continue
            for seed in range(1, seeds + 1):
                t1 = time.time()
                P = family_coords(fam, n, seed) if int(math.isqrt(n)) ** 2 == n or \
                    fam not in ("grid", "jittered_grid") else None
                n_eff = len(P)
                D = distance_matrix(P)
                # relative eps: 1% / 2% of the optimum of the eps=0 solve
                res0 = analyze(D, eps_list=(0,))
                opt = res0[0]["opt"]
                eps_abs = sorted({int(round(f * opt)) for f in absolute_eps})
                res = analyze(D, eps_list=(0,) + tuple(eps_abs))
                opt_edges = {tuple(sorted(e)) for t in
                             enumerate_band(D, 0)[1] for e in edge_keys(t)}
                for k, st in res.items():
                    # of the m_eps*n edge-occurrences in the band, how many sit
                    # on edges absent from every optimal tour?
                    st["band_edge_p0_fraction"] = (
                        st["n_band_edges_in_no_opt_tour"] / max(1, st["n_band_edges"]))
                row = dict(family=fam, n=n_eff, seed=seed, opt=opt,
                           eps_abs=eps_abs, row_seconds=round(time.time() - t1, 2),
                           stats={str(k): v for k, v in res.items()})
                # exact (A) sanity: p sums to n, Σp² self-check vs pair mean
                s0 = row["stats"]["0"]
                row["ok_sum_p"] = abs(s0["p_sum"] - n_eff) < 1e-9
                row["pair_selfcheck_abs"] = abs(s0["sum_p2"] - s0["pair_mean_overlap"])
                rows.append(row)
                print(f"{fam:14s} n={n_eff:3d} s={seed} m={s0['m']:<7d} "
                      f"Sump2={s0['sum_p2']:.4f} pairmean={s0['pair_mean_overlap']:.4f} "
                      f"gap={s0['entropy_gap']:.4f} p1={s0['n_universal']:3d} "
                      f"p0={s0['n_zero']:4d} t={time.time()-t1:.1f}s", flush=True)
    out = dict(rows=rows, seconds=round(time.time() - t0, 1),
               families=list(families), seeds=seeds,
               eps_relative=list(absolute_eps))
    if json_path:
        Path(json_path).parent.mkdir(parents=True, exist_ok=True)
        Path(json_path).write_text(json.dumps(out, indent=0))
    return out


def selftest(nmax=9, trials=12):
    """Validate enumerate_band against brute force (all (n-1)! tours)."""
    rng = np.random.default_rng(3)
    bad = 0
    for t in range(trials):
        n = int(rng.integers(5, nmax + 1))
        P = rng.integers(0, 6 if t % 3 == 0 else 400, size=(n, 2))
        while len({tuple(r) for r in P}) < n:
            P = rng.integers(0, 6 if t % 3 == 0 else 400, size=(n, 2))
        D = distance_matrix(P)
        for eps in (0, 1, 7):
            opt, tours, trunc = enumerate_band(D, eps)
            bopt, bcnt = brute_force_counts(D, eps)
            ok = (not trunc) and opt == bopt and len(tours) == bcnt
            bad += not ok
            if not ok:
                print("BAD", n, eps, opt, bopt, len(tours), bcnt)
    print("selftest bad", bad, "of", trials * 3)
    return bad


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, nargs="+", default=[6, 7, 8, 9, 10, 11, 12],
                    help="one value = n; two values 'n_min n_max' = inclusive range")
    ap.add_argument("--relaxes-opt", type=float, nargs="+", default=[0.01, 0.02],
                    help="epsilon bands as a fraction of L* (default 1%, 2%)")
    ap.add_argument("--seeds", type=int, default=3)
    ap.add_argument("--families", nargs="+", default=list(FAMILIES))
    ap.add_argument("--eps-rel", type=float, nargs="+", default=None)
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--json", default=None)
    a = ap.parse_args(argv)
    if a.selftest:
        return 1 if selftest() else 0
    ns = a.n if len(a.n) > 1 else [a.n[0]]
    if len(a.n) == 2 and a.n[1] > a.n[0]:
        ns = list(range(a.n[0], a.n[1] + 1))
    eps = a.eps_rel if a.eps_rel is not None else a.relaxes_opt
    run_grid(ns, a.seeds, a.families, eps, a.json, eps)
    return 0


if __name__ == "__main__":
    sys.exit(main())
