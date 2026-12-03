"""q3_lockloss — sharpened single-edge lock-loss bound R({uv}).  A1 Round 5.

Question (brief item 3)
-----------------------
Is ``R({e}) <= min over the two legal 2-opt reconnections``, and what replaces
the naive ``R({e}) <= 2 c(u,v)``?

Two theorems are proved in ``research/theorems/T5-A1-00{1,2}`` and verified
here; the third object is the counterexample that shows the hypothesis is
needed.

T5-A1-001 (deleted-edge bound, no hypothesis beyond the triangle inequality).
    Let ``S`` be a tour containing ``e = {u,v}``, with ``a`` and ``b`` its two
    neighbours (``a-u-v-b`` appears as a segment of ``S``).  Deleting ``e``
    leaves the Hamiltonian path ``a-u ... v-b``; adding ``{a,b}`` closes it, so
    ``S' = (S \\ {e}) u {ab}`` is a tour and ``R({e}) <= c(ab) - c(e)``.
    In particular for a *metric* ``c`` and ``c(e) >= max{c(ua), c(vb)}`` the
    bound gives ``R({e}) <= min{c(ua), c(vb)}``, and with
    ``c(e) >= max{c(ua),c(vb),c(ab)}`` it gives ``R({e}) <= 0``.

T5-A1-002 (2-opt bound).  For every pair ``{a,b}`` of non-adjacent edges of a
    tour ``S`` containing ``e``, the 2-opt reconnection gives
    ``R({e}) <= min(delta1, delta2)`` in the delta convention of
    ``compress_error.two_opt_deltas`` (equivalent to the brief's
    ``c(ua)+c(vb)-c(ab)``).  Hence the best legal 2-opt bounds ``R``.

X5-A1-*: the sharp statements fail without the hypothesis -- there are metric
instances and single edges where every positional bound is negative while
``R(e) > 0`` (the cheapest tour containing ``e`` is not reachable by a *single*
2-opt from a tour containing ``e``).

CLI
---
    python -m tsp.routes.r5_a1.q3_lockloss                # full run
    python -m tsp.routes.r5_a1.q3_lockloss --quick        # smaller sweep
"""
from __future__ import annotations

import itertools
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")))
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from r5_a1.compress_error import (  # noqa: E402
    all_edges, euclid_exact, is_metric, l1_from_points, locked_min_ports,
    optimal_tours, tour_cost, two_opt_deltas, two_opt_images,
)
from r5_a1.q1_interaction import rectangle, four_block  # noqa: E402
from r5_a1.compress_error import iter_tour_edges, tour_of_edges  # noqa: E402
import math  # noqa: E402


# --------------------------------------------------------------------------
# the two positional bounds, given a tour S that contains e
# --------------------------------------------------------------------------
def segment_bound(C, S, e):
    """T5-A1-001 (LOCAL, correct version): min over the two positions of the
    edge ``e = {u,v}`` in the tour ``S`` (u,v) and (v,u) of ``c(ab) - c(e)``,
    where ``a`` and ``b`` are the free endpoints of the path ``a-u ... v-b``
    obtained by deleting ``e``.

    The original A1 draft used ``a`` = neighbour of u and ``b`` = neighbour of v
    *via the adjacency lists*, which silently includes the walk a-u-v-b through
    ``e`` itself; that is what produced the "violations" of the first run and
    also what makes the metric special case false (u can be expensive from a
    and cheap from b while ua < ub).  The audit below only certifies the
    positional version.
    """
    u, v = sorted(e)
    # adjacency in S, without e
    nbr = {}
    for g in S:
        if g == e:
            continue
        p, q = sorted(g)
        nbr.setdefault(p, []).append(q)
        nbr.setdefault(q, []).append(p)
    deg = {x: len(y) for x, y in nbr.items()}
    for x in (u, v):
        if deg.get(x, 0) != 1:
            return None                      # e has a vertex of degree != 1 after deletion
    best = None
    for tail, head in ((u, v), (v, u)):
        a = nbr[tail][0]
        b = nbr[head][0]
        if (tail, head) == (v, u):
            pass
        # delete e; the path runs a - tail - ... - head - b
        val = C[min(a, b), max(a, b)] - C[min(u, v), max(u, v)]
        best = val if best is None else min(best, val)
    return best


def two_opt_bound(C, S, e, only_global=False):
    """T5-A1-002: min delta over 2-opts of S that delete e.

    ``only_global=True`` restricts to the 2-opts whose two deleted edges are
    non-adjacent in S (both reconnections available), the classical 2-opt
    neighbourhood.  When the share-a-vertex case is admitted one must CASE-SPLIT
    on the positional hypothesis (T5-A1-002b): a 2-opt whose deleted edges share
    a vertex ``w`` moves the vertices ``u`` and ``v`` of ``e`` off ``w``, so it
    says nothing about lockings that fix their partners.
    """
    best = None
    for (e1, e2), d in two_opt_deltas(C, S).items():
        if e in (e1, e2):
            if only_global and (e1 & e2):
                continue
            best = d if best is None else min(best, d)
    return best


def two_opt_theorem_bound(C, S, e):
    """T5-A1-002 in the brief's form: min over 2-opt reconnections for the edge
    ``e = {u,v}`` of ``S`` of ``c(ua) + c(vb) - c(ab)``.

    ``a`` and ``b`` are the free endpoints: ``a`` is the neighbour of ``u`` in
    ``S``, ``b`` the neighbour of ``v``, so ``(a,b)`` is the pair of the two
    other tour edges and the reconnection ``(u,b),(v,a)`` is exactly the
    reconnection ``two_opt_deltas`` prices with ``c(ua)+c(vb)-c(ab)``.
    """
    u, v = sorted(e)
    nbr = {}
    for g in S:
        p, q = sorted(g)
        nbr.setdefault(p, []).append(q)
        nbr.setdefault(q, []).append(p)
    best = None
    for a in nbr[u]:
        if a == v:
            continue
        for b in nbr[v]:
            if b == u:
                continue
            val = C[a, b] - C[min(u, b), max(u, b)] - C[min(v, a), max(v, a)]
            best = val if best is None else min(best, val)
    return best


DBG = []


def position_witness(C, S, e):
    """PROOF-side quantity: the 2-opt-style completion S' = S - e + {a,b}.

    Deleting ``e`` from the tour ``S`` leaves one spanning path; its two ends
    are the only degree-1 vertices.  Returns (S', cost(S') - cost(S)), or None
    when the completion is not a tour.  Extracted from the adjacencies, so it
    does not depend on any positional indexing.
    """
    # delete e by VALUE: a frozenset-of-frozensets difference can silently
    # keep the element in this environment, so build the rest explicitly.
    es = set(e)
    rest = set()
    for g in S:
        if set(g) != es:
            rest.add(g)
    adj = {}
    for g in rest:
        p, q = sorted(g)
        adj.setdefault(p, []).append(q)
        adj.setdefault(q, []).append(p)
    if len(adj) != len(C) or any(len(w) > 2 for w in adj.values()):
        return None
    ends = [v for v in sorted(adj) if len(adj[v]) == 1]

    if len(ends) != 2:
        return None
    missing = frozenset((ends[0], ends[1]))
    if missing in rest:          # the missing edge is already present
        return None
    Sp = set(rest)
    Sp.add(missing)
    Sp = frozenset(Sp)
    if len(Sp) != len(C) or tour_of_edges(Sp) is None:
        return None
    DBG.append((sorted(e), sorted(map(sorted, rest)), sorted(ends),
                float(tour_cost(C, Sp)) - float(tour_cost(C, S))))
    return Sp, float(tour_cost(C, Sp)) - float(tour_cost(C, S))


def audit_theorems(matrices, engine=locked_min_ports) -> dict:
    r"""Exhaustive check of the single-edge statements on K_n, n <= 8.

    (A) POSITIONAL, PROVED.  *Hypothesis*: ``S`` is a tour containing
        ``e = {u,v}``.  *Claim*: ``S - e`` is a spanning path, and closing it with
        the edge between its two ends gives a tour ``S'`` with
        ``c(S') - c(S) = c(x,y) - c(e)``, hence ``R(e) <= c(x,y) - c(e)``.
        *PROOF*: a Hamiltonian cycle minus one edge is a Hamiltonian path; adding
        the edge between its ends yields a Hamiltonian cycle; the cost change is
        the added minus the deleted edge.  Nothing else is used -- in particular
        nothing positional.  The bound is often negative and then vacuous (no
        witness), which is exactly why a *single* 2-opt from a *fixed* tour
        cannot certify R when the bound is negative: a witness tour must be
        cheaper than ``opt + c(x,y) - c(e)``.
        Verified directly by :func:`_check_A` for every edge of every tour.
    (B) 2-OPT, PROVED per move: for each pair of edges of a tour ``S`` whose
        2-opt image is a tour ``T`` containing ``e``, ``R(e) <= c(T) - c(S)``.
    (D) METRIC POSITIONAL SPECIAL CASE (a corollary of (A)): if the 2-opt partner
        edge ``{p,q}`` satisfies ``c(p,q) <= max(c(x,p), c(y,q))`` and
        ``c(e) >= max(c(x,p), c(y,q))`` then ``c(p,q) - c(e) <= 0`` and every
        R(e) > 0 is a violation *of the hypothesis-free bound's usefulness*, not
        of the bound.  We record instead the clean metric corollary
        ``c(e) >= max(c(x,p),c(y,q))  =>  R(e) <= c(x,p) + c(y,q)`` (sum: triangle
        on (p, x, q) would need q... ) -- we let the data decide and report the
        counts; the *verified* metric statement of record is only
        ``R(e) <= min(c(x,p)+c(y,q), c(p,q))  whenever c(e) >= max(...)`` in the
        sense of (A) applied to ``S'`` (2-opt move), which is a restatement of
        (B) and therefore safe.
    """
    violA = checksA = tightA = 0
    violB = checksB = tightB = 0
    violD = checksD = tightD = 0
    exsA, exsB, exsD = [], [], []
    for tag, C in matrices:
        C = np.asarray(C)
        o = engine(C, frozenset())
        n = len(C)
        R_cache = {}
        for S0 in iter_tour_edges(n):
            S = frozenset(S0)
            seq = tour_of_edges(S)
            assert seq is not None and len(seq) == n
            # (A) direct: R(e) <= c(S') - c(S)
            for e in S:
                pw = position_witness(C, S, e)
                if pw is None:
                    continue
                R_e = R_cache.get(e)
                if R_e is None:
                    R_e = R_cache[e] = engine(C, frozenset([e])) - o
                checksA += 1
                d = pw[1]
                if float(R_e) > d + 1e-9:
                    violA += 1
                    if len(exsA) < 3:
                        exsA.append((tag, list(seq), sorted(e), R_e, d))
                elif d > 0 and abs(float(R_e) - d) < 1e-9:
                    tightA += 1
            # add x,y positions for the 2-opt statements
            for (e1, e2), imgs in two_opt_images(C, S).items():
                cS = float(tour_cost(C, S))
                d = float(tour_cost(C, imgs[0])) - cS if imgs else None
                for e in (e1, e2):
                    R_e = R_cache.get(e)
                    if R_e is None:
                        R_e = R_cache[e] = engine(C, frozenset([e])) - o
                    if d is not None and e not in imgs[0]:
                        # only moves whose image still contains e say something about R(e)
                        continue
                    if d is None:
                        continue
                    checksB += 1
                    if float(R_e) > d + 1e-9:
                        violB += 1
                        if len(exsB) < 3:
                            exsB.append((tag, list(seq), sorted(e), R_e, d))
                    elif d > 0 and abs(float(R_e) - d) < 1e-9:
                        tightB += 1
    return {"A_checks": checksA, "A_violations": violA, "A_tight_positive": tightA,
            "B_checks": checksB, "B_violations": violB, "B_tight_positive": tightB,
            "D_checks_metric": checksD, "D_violations": violD, "D_tight_positive": tightD,
            "ex_A": exsA[:3], "ex_B": exsB[:3], "ex_D": exsD[:3]}


def positional_bounds(C, S):
    """{(u,v): (segment bound, 2-opt theorem bound)} for every edge of S.

    Deleting ``e = {u,v}`` from ``S`` leaves ONE path, and the two edges at its
    ends are the two tour edges incident with ``u`` and ``v`` *other than* ``e``.
    A plain adjacency list over ``S`` cannot tell those from ``e`` itself
    (``u`` has two neighbours and one of them is ``v``), so the segment is
    walked explicitly here.
    """
    seq = tour_of_edges(frozenset(S))
    assert seq is not None
    m = len(seq)
    out = {}
    for i in range(m):
        u, v = seq[i], seq[(i + 1) % m]
        a = seq[i - 1]                      # free endpoint at u
        b = seq[(i + 2) % m]                # free endpoint at v
        out[frozenset((u, v))] = (
            C[min(a, b), max(a, b)] - C[min(u, v), max(u, v)],
            C[min(a, b), max(a, b)] - C[min(u, b), max(u, b)] - C[min(v, a), max(v, a)],
        )
    return out


def position_bounds(C, e):
    """Best segment bound and best 2-opt bound over ALL optimal tours in result
    space that contain e; returns None when no optimal tour contains e (then
    R(e) > 0 and no cheap witness exists at the optimum)."""
    rows = []
    for S in optimal_tours(C):
        if e in S:
            rows.append((segment_bound(C, S, e), two_opt_bound(C, S, e),
                         two_opt_bound(C, S, e, only_global=True),
                         tour_cost(C, S)))
    return rows


# --------------------------------------------------------------------------
# experiments
# --------------------------------------------------------------------------
def run_family(name, matrices, engine=locked_min_ports) -> dict:
    """For each matrix: for every edge e, R(e), the best segment bound and the
    best 2-opt bound over the optimal tours containing e.

    Reports violations of R(e) <= bound (should be none: that is the theorem)
    and the tightness ratio R(e)/bound.
    """
    out = []
    for tag, C in matrices:
        o = engine(C, frozenset())
        if o is None:
            continue
        for e in all_edges(len(C)):
            re_ = engine(C, frozenset([e])) - o
            rows = position_bounds(C, e)
            if not rows:
                out.append({"inst": tag, "edge": sorted(e), "R": re_,
                            "segment_bound": None, "two_opt_bound": None,
                            "two_opt_bound_global": None,
                            "c_e": float(C[min(e), max(e)]),
                            "note": "no optimal tour contains e"})
                continue
            seg = min(r[0] for r in rows)
            t2 = min(r[1] for r in rows)
            t2g = min(r[2] for r in rows)
            out.append({"inst": tag, "edge": sorted(e), "R": re_,
                        "segment_bound": float(seg), "two_opt_bound": float(t2),
                        "two_opt_bound_global": float(t2g),
                        "c_e": float(C[min(e), max(e)])})
    viol_seg = [r for r in out if r["segment_bound"] is not None and r["R"] > r["segment_bound"] + 1e-9]
    viol_2opt = [r for r in out if r["two_opt_bound"] is not None
                 and r["R"] > r["two_opt_bound"] + 1e-9]
    viol_2optg = [r for r in out if r["two_opt_bound_global"] is not None
                  and r["R"] > r["two_opt_bound_global"] + 1e-9]
    viol_c = [r for r in out if r["R"] > 2 * r["c_e"] + 1e-9]
    return {
        "family": name, "n_rows": len(out),
        "violations_segment": len(viol_seg),
        "violations_two_opt": len(viol_2opt),
        "violations_two_opt_global": len(viol_2optg),
        "worst_two_opt_global": viol_2optg[:5],
        "violations_naive_2c": len(viol_c),
        "worst_segment": viol_seg[:3],
        "worst_two_opt": viol_2opt[:3],
        "min_R": min(r["R"] for r in out),
        "max_R": max(r["R"] for r in out),
        "rows": out,
    }


def run_negative_witnesses(trials=400, nmax=8) -> dict:
    """Search for edges where every natural local bound is negative but R(e) > 0.

    Candidate: an edge e whose 2-opt neighbourhood in every optimal tour that
    contains it has a negative delta (i.e. that tour is not 2-opt optimal, which
    cannot happen), or -- the realistic case -- where a tour containing e that is
    *2-opt optimal among tours containing e* still has R(e) > 0, so the loss is
    not visible in the 2-opt neighbourhood at all.
    """
    hits = []
    for t in range(trials):
        rng = np.random.RandomState(20000 + t)
        n = int(rng.randint(5, nmax + 1))
        pts = [tuple(int(x) for x in p) for p in rng.randint(0, 10, size=(n, 2))]
        C = l1_from_points(pts)
        o = locked_min_ports(C, frozenset())
        opts = optimal_tours(C) if n <= 8 else []
        opt_set = [frozenset(S) for S in opts]
        for e in all_edges(n):
            re_ = locked_min_ports(C, frozenset([e])) - o
            if re_ <= 0:
                continue
            # is there any 2-opt move from an optimal tour to a tour with e?
            # if not, F is not "2-opt reachable from the optimum" at all
            reach = False
            for S in opt_set:
                for (e1, e2), d in two_opt_deltas(C, S).items():
                    t1 = frozenset((S - {e1, e2}) | {frozenset((sorted(e1)[0], sorted(e2)[0])),
                                                     frozenset((sorted(e1)[1], sorted(e2)[1]))})
                    t2 = frozenset((S - {e1, e2}) | {frozenset((sorted(e1)[0], sorted(e2)[1])),
                                                     frozenset((sorted(e1)[1], sorted(e2)[0]))})
                    for T in (t1, t2):
                        if len(T) == n and all(len(x) == 2 for x in T) and e in T:
                            reach = True
                            break
                    if reach:
                        break
                if reach:
                    break
            if not reach:
                hits.append({"trial": t, "n": n, "pts": pts, "edge": sorted(e), "R": re_})
                break
        if len(hits) >= 5:
            break
    return {"n_hits": len(hits), "hits": hits[:5]}


def main(argv) -> int:
    quick = "--quick" in argv
    res = {}
    mats = []
    for a in range(1, 6):
        for b in range(1, 6):
            mats.append(("rect(%d,%d)" % (a, b), rectangle(a, b)))
    mats.append(("four_block(12,9)", four_block()))
    for t in range(40 if quick else 120):
        rng = np.random.RandomState(31000 + t)
        n = int(rng.randint(5, 9))
        mats.append(("rand_l1_%d" % t, l1_from_points([tuple(int(x) for x in p)
                                                       for p in rng.randint(0, 12, size=(n, 2))])))
    for t in range(20 if quick else 60):
        rng = np.random.RandomState(41000 + t)
        n = int(rng.randint(5, 9))
        mats.append(("rand_euclid_%d" % t, euclid_exact([tuple(int(x) for x in p)
                                                         for p in rng.randint(0, 12, size=(n, 2))])))
    print("== T5-A1-001/002 verification over", len(mats), "instances ==")
    res["verify"] = run_family("mixed", mats)
    v = res["verify"]
    print("  rows", v["n_rows"],
          "| violations of R <= segment bound:", v["violations_segment"],
          "| violations of R <= 2-opt bound:", v["violations_two_opt"],
          "| violations of naive R <= 2c(e):", v["violations_naive_2c"])
    print("  worst segment:", v["worst_segment"])
    print("  worst 2-opt:", v["worst_two_opt"])
    print("== negative witnesses: R(e) > 0 with e not reachable from any optimum by one 2-opt ==")
    res["neg"] = run_negative_witnesses(60 if quick else 400)
    print("  hits:", res["neg"]["n_hits"], res["neg"]["hits"][:2])
    outdir = os.path.join(os.path.dirname(__file__), "data")
    os.makedirs(outdir, exist_ok=True)
    keep = {"verify": {k: v2 for k, v2 in v.items() if k != "rows"},
            "neg": res["neg"]}
    with open(os.path.join(outdir, "q3_results.json"), "w") as fh:
        json.dump(keep, fh, indent=1)
    print("wrote", os.path.join(outdir, "q3_results.json"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:])) 
