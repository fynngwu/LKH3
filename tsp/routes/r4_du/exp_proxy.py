"""P1/P2 — cheap alpha proxies vs LKH's exact alpha.

Reference: the alpha table LKH itself computes in `GenerateCandidates`
(`research/... data/raw/dump_<inst>_k<k>/alpha.txt`), which is the ground truth
this experiment is about.

Proxies (all use the SAME prices pi as LKH, so the comparison isolates the
*tree* and the *restricted dual*, not the ascent):
  P0  `full`     : textbook alpha at LKH's pi (dual_core.chosen_root_1tree +
                   alpha_all_pairs).  If this already disagrees with LKH, the
                   disagreement is in the tree, not in a "cheap proxy".
  P1  `lkh-restricted-sub` : alpha restricted to the k-NN subgraph (LKH's
                   own rule for the cheapest pairs): holding-forest sensitivity
                   of the k-NN graph at the same pi.  An O(nk) computation.
  P2  `nn-mst`   : holding-forest sensitivity of the full K_n MST but with the
                   star row replaced by the same `q_v` rule (no full-graph
                   path-max needed for star rows) -- isolates cost of the star.
  P3  `pi0`      : alpha at pi = 0, same tree machinery (upper bound on what
                   the ascent buys).
  P4  `knn-geom` : pure geometry score (distance to the k-th NN), no dual.

Metrics: on the restricted pool U = {(i,j) : j in the symmetric k-NN of i}:
  * top-k membership precision/recall against the reference's own top-k over U
  * Spearman / Kendall tau over U
  * "new edges": pairs LKH kept that are NOT in U (they are the ones a
    restricted computation would have to invent another score for).

Usage:
  .venv/bin/python tsp/routes/r4_du/exp_proxy.py --instances eil51 pr1002 --k 8
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tsp" / "routes" / "r4_du"))
import dual_core as dc  # noqa: E402
from exp_alpha_value import read_dump  # noqa: E402

DATA = ROOT / "tsp" / "routes" / "r4_du" / "data"


def read_candfile(path, n=None):
    """Parse LKH's CANDIDATE_FILE: {node_id: [(To, alpha), ...]} in order."""
    lines = open(path).read().split("\n")
    real = {}
    for l in lines[1:]:
        t = l.split()
        if not t or t[0] in ("EOF", "-1"):
            continue
        node = int(t[0])
        cnt = int(t[2])
        vals = list(map(int, t[3:3 + 2 * cnt]))
        real[node] = [(vals[2 * k], vals[2 * k + 1]) for k in range(cnt)]
    return real


def lkh_topk_from_file(candfile, n):
    """LKH's ACTUAL candidate lists, as 0-based index lists (ground truth)."""
    real = read_candfile(candfile)
    return [[to - 1 for (to, a) in real.get(i + 1, [])] for i in range(n)]


def lkh_topk(A, n, k, maxalpha):
    """Emulation of GenerateCandidates' insertion rule (documented, NOT ground truth:
    it cannot know the pre-insertion state of nodes before the annular sweep)."""
    rows = {}
    for a, b, d, al in A:
        rows.setdefault(a - 1, []).append((b - 1, int(d), int(al)))
    out = []
    for i in range(n):
        cand = []
        for (to, d, a) in rows.get(i, []):
            if a > maxalpha:
                continue
            if len(cand) == k and (a > cand[-1][2] or (a == cand[-1][2] and d >= cand[-1][1])):
                continue
            cand.append((to, d, a))
            cand.sort(key=lambda t: (t[2], t[1], t[0]))
        out.append(cand)
    return out


def topk_from_matrix(Amat, pairs, k, valid_mask=None):
    """Top-k per row over the pair pool (pairs: (i,j) arrays)."""
    n = Amat.shape[0]
    res = []
    by_i = {}
    for (i, j) in pairs:
        by_i.setdefault(i, []).append(j)
    for i in range(n):
        js = by_i.get(i, [])
        if valid_mask is not None:
            js = [j for j in js if valid_mask[i, j]]
        js.sort(key=lambda j: (int(Amat[i, j]), j))
        res.append(js[:k])
    return res


def spearman_fast(x, y):
    rx = np.argsort(np.argsort(x))
    ry = np.argsort(np.argsort(y))
    if len(x) < 3:
        return 1.0
    return float(np.corrcoef(rx, ry)[0, 1])


def kendall_sub(x, y, rng, m=4000):
    """Kendall tau-b on a random subset of pairs (O(m^2) vectorised blocks)."""
    L = len(x)
    if L < 3:
        return 1.0
    m = min(m, L)
    idx = np.sort(rng.choice(L, size=m, replace=False)) if L > m else np.arange(L)
    a = x[idx].astype(np.float64)
    b = y[idx].astype(np.float64)
    sa = np.sign(a[:, None] - a[None, :])
    sb = np.sign(b[:, None] - b[None, :])
    iu = np.triu_indices(m, 1)
    sa = sa[iu]
    sb = sb[iu]
    conc = ((sa * sb) > 0).sum()
    disc = ((sa * sb) < 0).sum()
    ta = ((sa == 0) & (sb != 0)).sum()
    tb = ((sb == 0) & (sa != 0)).sum()
    den = np.sqrt((conc + disc + ta) * (conc + disc + tb))
    return float((conc - disc) / den) if den > 0 else 0.0


def eval_agreement(ref_top, prox_top, pool_pairs, k):
    """Precision/recall of proxy top-k (over the pool) against ref top-k (over the pool)."""
    ref_sets = [set(t[:k]) for t in ref_top]
    prox_sets = [set(t[:k]) for t in prox_top]
    P = R = 0.0
    npair = 0
    for a, b in zip(ref_sets, prox_sets):
        if not a and not b:
            continue
        inter = len(a & b)
        P += inter / max(1, len(b))
        R += inter / max(1, len(a))
        npair += 1
    return P / max(1, npair), R / max(1, npair)


# ===========================================================================
# Assignment (cycle-cover) dual: r^y_{ij} = c_ij - y_i - y_j with
# min_z sum r y_v(z(v)) >= 0  <=>  sum r y_v(i) - y_v(i-1) >= 0 on cycles
# This is the Level-0 "anti-1-tree" price system of L4-DU-001.
# ===========================================================================
def assignment_dual(D, pi, iters=300, step=None):
    """Normalised ascent on the assignment LP dual (anti-1-tree prices).

    Prices are the 1-tree pi (WLOG, since only differences matter); the map is
    y_i = pi_i * S + (n - 2i) * theta * S  -- i.e. an anti-symmetric tilt, which
    is exactly the null-ish direction a 1-tree relaxation leaves expensive.
    `theta` is computed by *exact* evaluation of Phi on the identity cycle
    (sum r y_{i+1}(i) - y_i(i)), the case Level 0 makes free.
    """
    n = D.shape[0]
    S = int(pi.max() - pi.min() + 1)
    y = pi.astype(np.int64).copy()
    base = y.copy()
    # Phi for the returned solution (identity cycle)
    def Phi(yy):
        rr = D - yy[:, None] - yy[None, :]
        return int(np.sum(rr[np.arange(n), (np.arange(n) + 1) % n]))
    # line search over the tilt coefficient using the exact identity-cycle value
    best = None
    for sgn in (-1, 1):
        lo, hi = 0, 4 * S
        for _ in range(40):     # bisection on the integer tilt
            mid = (lo + hi) // 2
            yy = y + sgn * mid * (n - 2 * np.arange(n)).astype(np.int64)
            ph = Phi(yy)
            if ph > 0:
                hi = mid
            else:
                lo = mid + 1
        yy = y + sgn * lo * (n - 2 * np.arange(n)).astype(np.int64)
        ph = Phi(yy)
        if best is None or ph > best[0]:
            best = (ph, yy)
    return best[1], best[0]


def run(inst, k, rng_seed=0):
    dumpdir = DATA / "raw" / f"dump_{inst}_k{k}"
    head, ids, N, A = read_dump(dumpdir / "alpha.txt")
    n = len(ids)
    pos = {v: i for i, v in enumerate(ids)}
    perm = np.array([pos[v] for v in range(1, n + 1)])
    maxalpha = int(head["MaxAlpha"])
    pi = np.array([N[v][2] for v in ids], dtype=np.int64)
    D, _ = dc.load_matrix(inst)
    rng = np.random.default_rng(rng_seed)
    # reference alpha as an n x n matrix (indexed by 0-based ids)
    AML = np.full((n, n), np.iinfo(np.int64).max // 2, dtype=np.int64)
    for a, b, d, al in A:
        AML[pos[a], pos[b]] = int(al)
    candfile = dumpdir / "cand.txt"
    ref_top = lkh_topk_from_file(candfile, n) if candfile.exists() else \
        [[t[0] for t in c] for c in lkh_topk(A, n, k, maxalpha)]
    nn = dc.knn_pairs(D, k)
    Usym = dc.subgraph_mask(n, nn, sym=True)
    IU = np.nonzero(np.tril(Usym, -1))
    pool_pairs = list(zip(IU[0], IU[1]))
    Uf = Usym | Usym.T
    out = {"instance": inst, "n": n, "k": k, "MaxAlpha": maxalpha,
           "pi_sum": int(pi.sum())}
    # how many LKH-kept pairs are outside U
    inU = 0
    tot = 0
    for i in range(n):
        for to in ref_top[i]:
            tot += 1
            inU += int(Usym[i, to])
    out["ref_entries"] = tot
    out["ref_entries_in_U"] = inU
    out["frac_ref_in_U"] = inU / max(1, tot)
    # ---------- reference restricted to pool U ----------
    refU = []
    for i in range(n):
        js = [j for j in ref_top[i] if Usym[i, j]]
        js.sort(key=lambda j: (int(AML[i, j]), D[i, j], j))
        refU.append(js)
    # ---------- P0 textbook alpha at LKH pi ----------
    t0 = time.time()
    ot = dc.chosen_root_1tree(D, pi)
    a0, _ = dc.alpha_all_pairs(D, pi, ot)
    t0 = time.time() - t0
    top0 = [sorted([j for j in range(n) if j != i and Usym[i, j]],
                   key=lambda j: (int(a0[i, j]), j))[:k] for i in range(n)]
    P, R = eval_agreement(refU, top0, pool_pairs, k)
    out["P0_full"] = {"prec": P, "rec": R, "t": t0,
                      "tau_U": kendall_sub(np.array([int(AML[i, j]) for (i, j) in pool_pairs]),
                                           np.array([int(a0[i, j]) for (i, j) in pool_pairs]), rng),
                      "star_neg": int((a0[np.arange(n) == ot.root] < 0).sum())}
    # ---------- P1 restricted alpha on the k-NN subgraph ----------
    t0 = time.time()
    a1, dad1, reach = dc.alpha_on_subgraph(D, pi, Usym)
    t0 = time.time() - t0
    conn = bool(reach.all())
    top1 = []
    for i in range(n):
        js = [j for j in range(n) if Usym[i, j] and a1[i, j] >= 0]
        js.sort(key=lambda j: (int(a1[i, j]), j))
        top1.append(js[:k])
    P, R = eval_agreement(refU, top1, pool_pairs, k)
    valid = np.array([a1[i, j] >= 0 for (i, j) in pool_pairs])
    out["P1_knn_sub"] = {"prec": P, "rec": R, "t": t0, "connected": conn,
                         "frac_pairs_path": float(valid.mean()),
                         "tau_U": kendall_sub(np.array([int(AML[i, j]) for (i, j) in pool_pairs])[valid],
                                              np.array([int(a1[i, j]) for (i, j) in pool_pairs])[valid], rng)}
    # ---------- P2 star-row-free MST alpha (K_n MST, alpha off-star only) ----------
    # identical to P0 off the star; differs only where the reference top-k
    # includes star edges.  Reported as the share of star entries in ref top-k.
    v = ot.root
    star_entries = sum(1 for i in range(n) for j in refU[i] if i == v or j == v)
    out["P2_star_share"] = star_entries / max(1, sum(len(t) for t in refU))
    # ---------- P3 alpha at pi = 0 ----------
    t0 = time.time()
    a3 = dc.alpha_all_pairs(D, np.zeros(n, dtype=np.int64))[0]
    t0 = time.time() - t0
    top3 = [sorted([j for j in range(n) if j != i and Usym[i, j]],
                   key=lambda j: (int(a3[i, j]), j))[:k] for i in range(n)]
    P, R = eval_agreement(refU, top3, pool_pairs, k)
    out["P3_pi0"] = {"prec": P, "rec": R, "t": t0}
    # ---------- P4 pure geometry: distance rank ----------
    top4 = [sorted([j for j in range(n) if j != i and Usym[i, j]],
                   key=lambda j: (int(D[i, j]), j))[:k] for i in range(n)]
    P, R = eval_agreement(refU, top4, pool_pairs, k)
    out["P4_geom"] = {"prec": P, "rec": R}
    # ---------- P5 assignment (anti-1-tree) dual restricted to U ----------
    t0 = time.time()
    ay, ph = assignment_dual(D, pi)
    t0 = time.time() - t0
    ry = D - ay[:, None] - ay[None, :]
    top5 = [sorted([j for j in range(n) if j != i and Usym[i, j]],
                   key=lambda j: (int(ry[i, j]), j))[:k] for i in range(n)]
    P, R = eval_agreement(refU, top5, pool_pairs, k)
    out["P5_assign"] = {"prec": P, "rec": R, "t": t0, "phi_identity": ph,
                        "frac_neg_pairs_U": float((np.array([ry[i, j] for (i, j) in pool_pairs]) < 0).mean())}
    # ---------- diagnostics: monotonicity in distance (SEE BELOW) ----------
    # For ANY MST-holding-forest alpha at any prices: alpha(i,j) + maxpath(i,j)
    # = r^pi(i,j).  Because r^pi is NOT monotone in c, the ordering of alpha can
    # invert the ordering of distance.  That is not a bug; it is the definition
    # (alpha > 0 means "cheaper to route via the tree than to buy e").
    def diag(Amat):
        d_ = np.array([D[i, j] for (i, j) in pool_pairs], dtype=np.float64)
        a_ = np.array([int(Amat[i, j]) for (i, j) in pool_pairs], dtype=np.float64)
        rho = spearman_fast(d_, a_)
        tau = kendall_sub(d_, a_, rng)
        return {"spearman_alpha_vs_dist": rho, "kendall_alpha_vs_dist": tau}
    out["diag_ref"] = diag(AML)
    out["diag_P0"] = diag(a0)
    out["diag_P1"] = diag(np.where(a1 >= 0, a1, 10 ** 9))
    out["diag_P4_is_dist_rank"] = True
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--instances", nargs="+", default=["eil51"])
    ap.add_argument("--k", type=int, default=8)
    ap.add_argument("--out", default="proxy_results.json")
    a = ap.parse_args(argv)
    res = []
    for inst in a.instances:
        t = time.time()
        r = run(inst, a.k)
        r["wall"] = time.time() - t
        res.append(r)
        print(json.dumps(r))
    (DATA / a.out).write_text(json.dumps(res, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--instances", nargs="+", default=["eil51"])
    ap.add_argument("--k", type=int, default=8)
    ap.add_argument("--out", default="proxy_results.json")
    a = ap.parse_args(argv)
    res = []
    for inst in a.instances:
        t = time.time()
        r = run(inst, a.k)
        r["wall"] = time.time() - t
        res.append(r)
        print(json.dumps(r))
    (DATA / a.out).write_text(json.dumps(res, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())


