"""experiment — coverage, soundness, rank correlations and the Doerfler marking rule (A4, Round 5).

Instances
---------
* **random** Euclid matrices n = 6..10 (``enumerate.random_instance``, nint
  rounding of uniform points), incumbent: LKH-3
  (``vendor/lkh3-official/LKH``), best of 5 one-shot seeds -- a solver output, never
  a reference optimum or reference tour.  Where LKH does not reach the optimum the
  row is kept with ``gap > 0`` (and the exact optimum tour is *not* substituted);
  the forbidden fallback is only used when the LKH tour is not a permutation.

Exactness
---------
For n <= 10 the experiment is **exhaustive**: every tour, hence ``R(e)`` and
``L_with(e)``, is known exactly.  The true values come from full enumeration and
never call the 1-tree bound; the certificate comes from the bound and never calls
the enumeration.  Soundness is then a table lookup, and is *not* assumed.

Levels (see L5-A4-001)
----------------------
``sure_lock`` / ``sure_ban``   ``L_without(e) + 1 <= c(T)``  and  ``L_with(e) + 1 <= c(T)``
        (single ``pi``, tie-safe, integer margin of 1; ``>`` against ``< c(T)``)
``tie_lock`` / ``tie_ban``     ``L_without(e) <= c(T)`` / ``L_with(e) <= c(T)`` (still tie-safe)
``sep_lock`` / ``sep_ban``     same two tests with the **exact** per-edge separation
        value ``max_pi L(e; pi)`` instead of one shared ``pi``.

The bound is always on the **full graph**; only ``L0`` prices depend on ``T``
(through the subgradient scale), never the graph.

Commands
--------
``.venv/bin/python -m tsp.routes.r5_a4.experiment --run``      full grid (n = 6..10)
``.venv/bin/python -m tsp.routes.r5_a4.experiment --demo``     one instance, table printed
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from itertools import combinations
from pathlib import Path

import numpy as np

_ROOT = Path(__file__).resolve().parents[3]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from tsp.routes.r5_a4 import certify as ct  # noqa: E402
from tsp.mathtools import coarsen  # noqa: E402

E = ct.normalize


# ---------------------------------------------------------------------------
# indicators
# ---------------------------------------------------------------------------
def alpha_nearness(D, pi) -> dict:
    """Alpha-nearness α(e) (Volgenant-Jonker), element hypothesis, at fixed prices.

    With ``w = D + pi_i + pi_j`` and ``d(x)`` = weight of the lightest edge at x
    in the MST of ``V \\ {x}`` (the "x-tree" adjacency value), the nearness of
    ``e = (a,b)`` is ``α(e) = w_e - (d(a) + d(b))``; a large α means including e
    forces a large increase of the lightest 1-tree, i.e. e is expensive to keep.
    Reported larger = more expensive (same orientation as R).
    """
    n = D.shape[0]
    W = ct.weights(D, pi)
    d = {}
    for v in range(n):
        rest = [y for y in range(n) if y != v]
        pairs = [(float(W[i][j]), i, j) for i in rest for j in rest if i < j]
        Elist = _mst_edges(pairs, n)
        inc = {x: [] for x in rest}
        for (i, j) in Elist:
            inc[i].append(float(W[i][j]))
            inc[j].append(float(W[i][j]))
        for x in range(n):
            if x == v:
                continue
            d[(v, x)] = min(inc[x]) if inc[x] else float("inf")
    alpha = {}
    for e in ct.complete_edges(n):
        a, b = e
        # d(a), d(b) from their own trees, each evaluated in the other's tree:
        # use the worst (largest) contraction, which is the element hypothesis
        dg = max(d[(b, a)] + d[(a, b)], d[(a, b)] + d[(b, a)])
        alpha[e] = float(W[a][b]) - dg
    return alpha


def _mst_edges(pairs, n):
    """Kruskal edge list of a minimum spanning forest on the pairs' vertices."""
    verts = sorted({x for (_, i, j) in pairs for x in (i, j)})
    par = {x: x for x in verts}

    def f(x):
        while par[x] != x:
            par[x] = par[par[x]]
            x = par[x]
        return x
    out = []
    for w, i, j in sorted(pairs):
        ri, rj = f(i), f(j)
        if ri != rj:
            par[ri] = rj
            out.append((i, j))
    return out


def two_opt_gain(D, T_edges) -> dict:
    """Exact gain of the best single 2-opt move that uses each edge of T.

    For e=(a,b) in T, the two 2-opt moves removing e and f (both in T) have gain
    ``c_e + c_f - c(a,c) - c(b,d)`` (and the mirrored pairing).  Reported per e:
    the max gain over partners f in T, 0 if none.  Purely structural, no prices.
    """
    n = max(max(e) for e in T_edges) + 1
    adj = {v: [] for v in range(n)}
    for a, b in T_edges:
        adj[a].append(b)
        adj[b].append(a)
    out = {}
    for e in T_edges:
        a, b = e
        bestg = 0.0
        for f in T_edges:
            if f == e:
                continue
            c_, d_ = f
            g1 = D[a][b] + D[c_][d_] - D[a][c_] - D[b][d_]
            g2 = D[a][b] + D[c_][d_] - D[a][d_] - D[b][c_]
            bestg = max(bestg, g1, g2)
        out[e] = bestg
    return out


def freq_over_optima(ts, edges):
    return {e: ct.true_nopt(ts, e) for e in edges}


# ---------------------------------------------------------------------------
# per-instance measurement
# ---------------------------------------------------------------------------
def measure(D, T, iters=1500, sep_iters=4000, source="lkh", name=""):
    n = D.shape[0]
    ts = ct.build_tour_space(D)
    T = list(T)
    cT = ct.tour_cost(D, T)
    optv = ts.opt
    Te = sorted(ct.normalize(f) for f in coarsen.tour_edges(T))
    # incumbent validity: a Hamiltonian cycle on the full graph
    assert ct.cycle_from_edges(Te, n) is not None
    pi, L0, _ = ct.hk_ascent(D, iters)
    r0 = pi - pi.min()
    alpha = alpha_nearness(D, r0)
    g2 = two_opt_gain(D, Te)
    fq = freq_over_optima(ts, Te)

    rows = []
    for e in Te:
        e = ct.normalize(e)
        b = ct.edge_bounds_pi(D, pi, e)
        # bounds on tours: min 1-tree - 2 sum(pi) (float); +-(n-1)*eps to integers
        L_without = b["L_lock"]
        L_with = b["L_ban"]
        ep = 1e-9 * max(1.0, n) * (1.0 + abs(float(np.abs(pi).max())))
        sure_lock = L_without + 1 <= cT - ep
        sure_ban = L_with + 1 <= cT - ep
        tie_lock = L_without <= cT - ep
        tie_ban = L_with <= cT - ep
        sp = ct.separation_bound(D, e, iters=sep_iters)
        sep_lock = sp["value"] <= cT - ep
        rows.append({
            "edge": list(e), "c_e": int(D[e[0]][e[1]]),
            "R": ct.true_R(ts, [e]), "n_opt": ct.true_nopt(ts, e),
            "L_without": L_without, "L_with": L_with,
            "sure_lock": bool(sure_lock), "sure_ban": bool(sure_ban),
            "tie_lock": bool(tie_lock), "tie_ban": bool(tie_ban),
            "sep_lock": bool(sep_lock), "sep_ban": bool(sp["value"] <= cT - ep),
            # Pagh: exact separation value of the ban side (tours through e)
            "sep_with": sp["value"],
            "nopt_sep": ct.true_nopt(ts, e),
            "alpha": float(alpha[e]), "two_opt": float(g2[e]),
            "freq": int(fq[e]),
            "in_all_opt": bool(ct.true_nopt(ts, e) == int(ts.opt_mask.sum())),
        })
    res = {
        "name": name, "n": n, "cT": cT, "opt": optv, "gap": cT - optv,
        "L0": float(L0), "hk_gap_ppm": (cT - L0) / max(1, cT) * 1e6,
        "incumbent_source": source,
        "n_tours": len(ts.tours), "n_opt_tours": int(ts.opt_mask.sum()),
        "mu": cT - float(L0),
        "rows": rows,
    }
    # --- soundness (exhaustive, independent of the bound) -------------------
    bad = []
    for r in rows:
        e = ct.normalize(r["edge"])
        if r["sure_lock"] and ct.improving_without(ts, e, cT):
            bad.append(("sure_lock", r["edge"]))
        if r["sure_ban"] and ct.improving_with(ts, e, cT):
            bad.append(("sure_ban", r["edge"]))
        if r["tie_lock"] and ct.improving_without(ts, e, cT):
            bad.append(("tie_lock", r["edge"]))
        if r["tie_ban"] and ct.improving_with(ts, e, cT):
            bad.append(("tie_ban", r["edge"]))
        if r["sep_lock"] and ct.improving_without(ts, e, cT):
            bad.append(("sep_lock", r["edge"]))
        if r["sep_ban"] and ct.improving_with(ts, e, cT):
            bad.append(("sep_ban", r["edge"]))
        # strict-certificate sanity: a certified lock must be in every optimum
        # only when the certificate is *strict* (margin >= 1) -- see the report.
    res["soundness_violations"] = bad
    return res


# ---------------------------------------------------------------------------
# aggregates
# ---------------------------------------------------------------------------
def spearman(x, y):
    """Spearman rho with average ranks (no scipy)."""
    def rank(v):
        order = sorted(range(len(v)), key=lambda i: v[i])
        r = [0.0] * len(v)
        i = 0
        while i < len(v):
            j = i
            while j + 1 < len(v) and v[order[j + 1]] == v[order[i]]:
                j += 1
            avg = (i + j) / 2.0
            for k in range(i, j + 1):
                r[order[k]] = -avg if True else avg      # descending: larger indicator -> smaller rank
            i = j + 1
        return r
    rx, ry = rank(x), rank(y)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    sx = sum((a - mx) ** 2 for a in rx) ** 0.5
    sy = sum((b - my) ** 2 for b in ry) ** 0.5
    if sx == 0 or sy == 0:
        return float("nan")
    return sum((a - mx) * (b - my) for a, b in zip(rx, ry)) / (sx * sy)


def correlations(results):
    """Spearman(descriptor, true loss) over all incumbent edges of the grid.

    Loss of edge e = ``best tour cost through e - opt`` = ``R(e)`` for e in the
    incumbent.  A *useful* indicator ranks cheap-to-keep edges first, i.e. it is
    NEGATIVELY correlated with R with strength ~1 (we report rho as computed
    against R directly, so the ideal value is -1).
    """
    pool = []
    for res in results:
        for r in res["rows"]:
            pool.append((res["name"], r))
    desc = {
        "R_exact(truth)": lambda r: r["R"],
        "sep_with_bound": lambda r: r["sep_with"],       # exact-with bound; larger = worse
        "L_without": lambda r: r["L_without"],           # larger = worse
        "L_with": lambda r: r["L_with"],
        "alpha_nearness": lambda r: r["alpha"],
        "two_opt_gain": lambda r: -r["two_opt"],
        "edge_length": lambda r: r["c_e"],
        "freq_over_optima": lambda r: -r["freq"],
    }
    out = {}
    truth = [r["R"] for _, r in pool]
    for k, f in desc.items():
        vals = [f(r) for _, r in pool]
        out[k] = spearman(vals, truth)
    return out, len(pool)


def coverage(results):
    n_edges = sum(len(r["rows"]) for r in results)
    def frac(key):
        return sum(1 for r in results for row in r["rows"] if row[key]) / max(1, n_edges)
    # conditional soundness: among certified locks, how often in ALL optima
    strict_in_all = sum(1 for r in results for row in r["rows"]
                        if row["sure_lock"] and row["in_all_opt"])
    strict_tot = sum(1 for r in results for row in r["rows"] if row["sure_lock"])
    tie_in_all = sum(1 for r in results for row in r["rows"]
                     if row["tie_lock"] and row["in_all_opt"])
    tie_tot = sum(1 for r in results for row in r["rows"] if row["tie_lock"])
    return {
        "n_instances": len(results), "n_incumbent_edges": n_edges,
        "sure_lock_frac": frac("sure_lock"), "sure_ban_frac": frac("sure_ban"),
        "tie_lock_frac": frac("tie_lock"), "tie_ban_frac": frac("tie_ban"),
        "sep_lock_frac": frac("sep_lock"), "sep_ban_frac": frac("sep_ban"),
        "strict_lock_in_all_opt": (strict_in_all, strict_tot),
        "tie_lock_in_all_opt": (tie_in_all, tie_tot),
        "mean_hk_gap_ppm": float(np.mean([r["hk_gap_ppm"] for r in results])),
        "n_optimal_incumbents": sum(1 for r in results if r["gap"] == 0),
        "n_nonoptimal_incumbents": sum(1 for r in results if r["gap"] > 0),
    }


# ---------------------------------------------------------------------------
# Doerfler marking experiment (exact evaluation)
# ---------------------------------------------------------------------------
def dorfler_experiment(D, T, block_size=2, thetas=(0.3, 0.5, 0.7, 0.9), k_rule=0.5):
    """Compare three marking rules at a fixed budget of marked BLOCKS.

    Blocks = consecutive path segments of the incumbent (size ``block_size``).
    Estimated error of a block ``est(B) = sum_best_tour_through_B - opt``
    (exact, so only the RULE is under test).  True loss ``loss(B) = same quantity``.

    Rules:
      ``top``       mark the m largest ``est`` blocks;
      ``dorfler``   mark the smallest set whose ``est`` covers ``theta`` of total;
      ``dorfler_k`` the m blocks with the largest ``est`` among those needed for
                    ``theta`` (Dörfler set truncated to the budget).
    Metric: true cost of the best tour consistent with the marks
    ``min{c(S) : S contains every marked block path}`` (exactly enumerated), plus
    the true total error of the marked blocks.
    """
    ts = ct.build_tour_space(D)
    n = D.shape[0]
    T = list(T)
    cT = ct.tour_cost(D, T)
    blocks = []
    for i in range(n):
        seq = [T[(i + k) % n] for k in range(block_size)]
        Eset = coarsen.tour_edges(seq)
        # a proper path must not close: for block_size >= 3 tour_edges adds (last,first)
        if block_size >= 3:
            Eset = frozenset(Eset) - {ct.normalize((seq[-1], seq[0]))}
        blocks.append((seq, Eset))
    est, loss = [], []
    for seq, Eset in blocks:
        v = ct.best_with(ts, Eset)
        est.append(0 if v is None else v - ts.opt)
        loss.append(0 if v is None else v - ts.opt)
    m = max(1, int(round(n * k_rule)))
    out = {}
    def evaluate(idx):
        marked = [blocks[i][1] for i in idx]
        keep = np.ones(len(ts.tours), dtype=bool)
        for Eset in marked:
            for f in Eset:
                keep &= ts.masks[ct.normalize(f)]
        best = int(ts.costs[keep].min()) if keep.any() else None
        return {"n_marked": len(idx), "best_cost": best,
                "excess": None if best is None else best - ts.opt,
                "true_marked_error": int(sum(loss[i] for i in idx)),
                "est_covered": float(sum(est[i] for i in idx))}
    total_est = sum(est)
    order = sorted(range(n), key=lambda i: (-est[i], i))
    out["top"] = evaluate(order[:m])
    for theta in thetas:
        picked = []
        acc = 0.0
        for i in order:
            if acc >= theta * total_est and picked:
                break
            picked.append(i)
            acc += est[i]
        out[f"dorfler@{theta}"] = evaluate(picked)
        out[f"dorfler_k@{theta}"] = evaluate(picked[:m])
    out["_blocks"] = {"est": est, "loss": loss, "m": m, "block_size": block_size}
    return out


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------
def _incumbent(D, runs=5, name="gen"):
    T = ct.lkh_tour(D, runs=runs, name=name)
    ts_opt = None
    return T


def run_grid(seeds=3, iters=1500, verbose=True):
    results, meta = [], []
    insts = []
    for n in (6, 7, 8, 9, 10):
        for s in range(seeds):
            insts.append((f"euclid_n{n}_s{s}", ct.random_matrix(n, 100 + s)))
    for name, D in insts:
        t0 = time.time()
        T = ct.lkh_tour(D, runs=5, name=name)
        ts = ct.build_tour_space(D)
        cT = ct.tour_cost(D, T)
        src = "lkh"
        if sorted(T) != list(range(len(D))):
            raise RuntimeError("LKH did not return a permutation")
        r = measure(D, T, iters=iters, name=name, source=src)
        results.append(r)
        if verbose:
            nn = sum(1 for row in r["rows"] if row["sure_lock"])
            nb = sum(1 for row in r["rows"] if row["sure_ban"])
            print(f"{name:16s} n={r['n']:2d} cT={r['cT']:6d} opt={r['opt']:6d} "
                  f"mu={r['mu']:8.2f} sure_lock={nn:2d} sure_ban={nb:2d} "
                  f"tie_lock={sum(1 for x in r['rows'] if x['tie_lock']):2d} "
                  f"sep_lock={sum(1 for x in r['rows'] if x['sep_lock']):2d} "
                  f"[{time.time()-t0:.1f}s]", flush=True)
        for row in r["rows"]:
            meta.append({"inst": name, **{k: v for k, v in row.items()}})
    return results, meta


def report(out, D, T):
    print(f"n={len(D)} c(T)={ct.tour_cost(D, T)} m={out['_blocks']['m']} "
          f"sum_est={sum(out['_blocks']['est'])} blocks={len(out['_blocks']['est'])}")
    for k, v in out.items():
        if k != "_blocks":
            print(f"   {k:16s} {v}")


def tie_study():
    """Reproduce the X5-A4-001 tie witness (and its strict-margin control)."""
    import numpy as np
    D = np.full((4, 4), 3.0)
    np.fill_diagonal(D, 0.0)
    D[0, 1] = D[1, 0] = 2.0
    D[2, 3] = D[3, 2] = 2.0
    ts = ct.build_tour_space(D)
    T = [0, 1, 2, 3]
    cT = ct.tour_cost(D, T)
    pi, L, _ = ct.hk_ascent(D, 500)
    print(f"c(T) = {cT}  OPT = {ts.opt}  n_opt_tours = {int(ts.opt_mask.sum())}  L(pi) = {L}")
    print(f"{'edge':>6} {'c_e':>4} {'n_opt':>5} {'L_without':>9} {'nonstrict_lock':>14} {'strict_lock':>11}")
    for e in ct.complete_edges(4):
        r = ct.edge_bounds_pi(D, pi, e)
        nonstrict = r["L_lock"] >= cT - 1e-9
        strict = r["L_lock"] + 1 <= cT - 1e-9
        print(f"{str(e):>6} {int(D[e[0]][e[1]]):>4} {ct.true_nopt(ts, e):>5} "
              f"{r['L_lock']:>9.1f} {str(nonstrict):>14} {str(strict):>11}")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--tie", action="store_true")
    ap.add_argument("--dorfler", action="store_true")
    ap.add_argument("--run", action="store_true")
    ap.add_argument("--demo", action="store_true")
    ap.add_argument("--seeds", type=int, default=3)
    ap.add_argument("--iters", type=int, default=1500)
    ap.add_argument("--out", default=str(Path(__file__).resolve().parent / "data" / "summary.json"))
    args = ap.parse_args(argv)
    if args.tie:
        tie_study()
        return 0
    if args.dorfler:
        print("# mature incumbent (LKH)")
        for n in (8, 10):
            D = ct.random_matrix(n, 100)
            T = ct.lkh_tour(D, runs=5, name=f"df{n}")
            report(dorfler_experiment(D, T, block_size=2), D, T)
        print("# non-optimal control: the half-median-cost tour of the enumerated space")
        for n, q in ((8, 0.5), (10, 0.33)):
            D = ct.random_matrix(n, 100)
            ts = ct.build_tour_space(D)
            order = np.argsort(ts.costs)
            T = list(ts.tours[order[int(q * len(order))]])
            report(dorfler_experiment(D, T, block_size=2), D, T)
        return 0
    if args.demo:
        D = ct.random_matrix(8, 100)
        T = ct.lkh_tour(D, runs=5, name="demo")
        r = measure(D, T, name="demo")
        print({k: v for k, v in r.items() if k != "rows"})
        for row in r["rows"]:
            print(row)
        return 0
    if not args.run:
        ap.print_help()
        return 0
    results, meta = run_grid(seeds=args.seeds, iters=args.iters)
    cov = coverage(results)
    corr, npool = correlations(results)
    print("\ncoverage:", cov)
    print("spearman vs R:", corr, "pool", npool)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"results": results, "coverage": cov, "rows": meta,
                               "spearman": corr, "pool": npool}, indent=1))
    print("written", out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
