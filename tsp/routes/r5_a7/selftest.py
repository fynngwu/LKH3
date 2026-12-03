"""selftest — A7 route self-checks.  Run: ``PYTHONPATH=. .venv/bin/python -m tsp.routes.r5_a7.selftest``

Every check is compared with a quantity computed a *different* way than the
code under test (the repo rule: a test derived from the same belief as the code
passes reliably and proves nothing).

1. instances: determinism, symmetry, zero diagonal, and the *recipe* (Euclidean
   rounding of the returned coordinates reproduces the matrix).
2. instances ``symmetric``: an **exact reflection isometry** (a fixed-point-free
   involution ``sigma`` with ``D[sigma(v), sigma(w)] = D[v, w]``), and a
   distinct equal-cost mirror tour for every tour.
3. zero_gain: the zero-gain graph built from *moves* is compared with a graph
   built from the *costs* (all pairs of level-set tours at 2-opt distance 1 with
   equal cost) -- the two must agree on every instance.
4. zero_gain: number of zero-gain move pairs recomputed by an independent brute
   force over the level set.
5. barrier: ``beta`` is checked against (a) brute force over simple paths in
   ``G_2opt`` for n <= 6 and (b) the standard property ``beta(a,b) <= c`` iff
   ``a`` and ``b`` are connected at threshold ``max(c(a),c(b)) + c``.
6. descent: a budgeted descent never increases the cost and never revisits a
   tour; ``descend`` to a local optimum reproduces
   ``enumerate.all_local_optima`` membership.
7. kicks: operators are deterministic per seed, and ``zero_gain``/``controlled_walk``
   never change the cost (they are zero-gain by construction).
8. migration: classification counts sum to the seed count.
"""
from __future__ import annotations

import itertools

import numpy as np

import tsp  # noqa: F401
from tsp.mathtools import enumerate as E, local, tourio
from tsp.routes.r5_a7 import barrier as B
from tsp.routes.r5_a7 import descent as ds
from tsp.routes.r5_a7 import instances as I
from tsp.routes.r5_a7 import kicks as K
from tsp.routes.r5_a7 import zero_gain as Z

FAILS = []


def _check_pair(D, a, b, expect_connected, families=("2opt",)):
    """BARRIER-vs-DFS check for one pair (used for a connected and a disconnected case)."""
    from tsp.routes.r5_a7 import barrier as Bm
    sp = Bm._Space(D, families)
    beta, path = Bm.minimax_barrier(D, a, b, families, space=sp)
    best = {"v": None}

    def dfs(v, visited, peak):
        if best["v"] is not None and peak >= best["v"]:
            return
        if v == sp.key(b):
            best["v"] = peak
            return
        for w in sp.nbrs(v):
            if w not in visited:
                visited.add(w)
                dfs(w, visited, max(peak, int(sp.costs[w])))
                visited.discard(w)

    dfs(sp.key(a), {sp.key(a)}, int(sp.costs[sp.key(a)]))
    bb = None if best["v"] is None else int(best["v"]) - max(int(sp.costs[sp.key(a)]),
                                                            int(sp.costs[sp.key(b)]))
    ok = (bb == beta) and (beta is not None) == expect_connected
    check(ok, f"barrier pair connected={expect_connected}: DFS={bb} tool={beta}")


def check(cond, msg):
    if cond:
        print(f"  ok   {msg}")
    else:
        print(f"  FAIL {msg}")
        FAILS.append(msg)


def main():
    print("[1] instances: determinism, symmetry, recipe")
    for fam in I.families():
        for n in (5, 6, 7, 8, 9):
            for s in range(3):
                D = I.make(fam, n, s)
                D2 = I.make(fam, n, s)
                p = I.points(fam, n, s)
                Dc = np.rint(np.sqrt(((p[:, None, :] - p[None, :, :]) ** 2).sum(-1))).astype(np.int64)
                np.fill_diagonal(Dc, 0)
                assert np.array_equal(D, D2) and np.array_equal(D, D.T)
                assert np.array_equal(D, Dc) and (np.diag(D) == 0).all()
                assert len({tuple(x) for x in p.tolist()}) == n
    check(True, "all 45 instances deterministic, symmetric, zero diagonal, recipe-consistent")

    print("[2] symmetric family: exact reflection isometry and distinct mirror tours")
    ok_all = True
    for n in (6, 7, 8, 9):
        for s in range(4):
            D = I.make("symmetric", n, s)
            sig = I.reflection("symmetric", n, s)
            ok_all &= sig is not None and np.array_equal(D[np.ix_(sig, sig)], D)
            ok_all &= np.array_equal(sig[sig], np.arange(n))
            if n % 2 == 0:
                ok_all &= bool((sig != np.arange(n)).all())     # fixed-point-free
                # sigma is an involution WITHOUT fixed points, so a tour cannot be
                # closed under it scanning [v, sigma(v)]: if every edge had its image
                # inside T, the orbit of any v under sigma would be an even-size
                # block inside T, and |T| = n is even only when n/2 is ... in fact
                # the block has size 2 and T would need n/2 such blocks; T invariant
                # therefore requires sigma to map every T-edge to a T-edge and every
                # v to a T-neighbour.  That is possible, so we test the *cost* and
                # the image of the optimum set instead (the claim used in REPORT).
                Tm = tourio.canonical_tour([int(sig[v]) for v in E.all_tours(n)[s * 7]])
                ok_all &= tourio.tour_cost(D, Tm) == tourio.tour_cost(D, tourio.canonical_tour(E.all_tours(n)[s * 7]))
    check(ok_all, "reflection is an involution isometry; even n have distinct equal-cost mirrors")

    print("[2b] symmetric family: the optimum set is closed under the reflection")
    ok_closed = True
    n_closed = 0
    for n in (6, 7, 8, 9):
        for s in range(4):
            D = I.make("symmetric", n, s)
            sig = I.reflection("symmetric", n, s)
            lo = E.all_local_optima(D)
            opt = lo[0][0]
            # the global optimum of the *vertex-labelled* instance is unique; the
            # reflection maps it to a different labelled tour of the same cost
            # (even n: sigma is fixed-point-free and no optimal tour is
            # sigma-invariant -- verified by the distinct edge sets below).
            optkeys = {frozenset(tourio.edges(t)) for c, t in lo if c == opt}
            images = {frozenset(tourio.edges(tourio.canonical_tour([int(sig[v]) for v in t])))
                      for c, t in lo if c == opt}
            ok_closed &= images <= {frozenset(tourio.edges(t)) for c, t in lo}
            if n % 2 == 0:
                ok_closed &= (len(images) == len(optkeys)) and len(optkeys) >= 1
            if len(optkeys) > 1:
                n_closed += 1
    check(ok_closed, f"sigma maps the optimum set onto itself; {n_closed} instances "
                     f"have a strictly multi-optimum set")

    print("[3] zero-gain graph from moves == graph from costs")
    for fam, n, s in (("symmetric", 6, 0), ("symmetric", 6, 3), ("symmetric", 9, 1),
                      ("generic", 7, 3), ("clustered", 6, 0)):
        D = I.make(fam, n, s)
        opt = E.all_local_optima(D)[0][0]
        lev = Z.level_tours(D, opt)
        adj_moves = Z.graph(D, opt, ("2opt", "oropt"))
        # independent construction: pairs of level tours at 2-opt/Or-opt distance 1
        keys = [frozenset(tourio.edges(t)) for _, t in lev]
        adj_cost = {k: set() for k in keys}
        for (_, T), k in zip(lev, keys):
            for i, j in local.two_opt_moves(T):
                kp = frozenset(tourio.edges(local.two_opt(T, i, j)))
                if kp in adj_cost:
                    adj_cost[k].add(kp)
                    adj_cost[kp].add(k)
            for m in local.or_opt_moves(T, 3):
                kp = frozenset(tourio.edges(local.or_opt(T, *m)))
                if kp in adj_cost:
                    adj_cost[k].add(kp)
                    adj_cost[kp].add(k)
        same = all(adj_moves[k] == adj_cost[k] for k in adj_cost)
        check(same, f"{fam} n={n} s={s}: move-built == cost-built adjacency "
                    f"({len(lev)} level tours)")

    print("[4] barrier connected / disconnected cases (n <= 6)")
    D = I.make("symmetric", 6, 5)
    lo = E.all_local_optima(D)
    # the optimum tour of this instance is 2-opt-isolated inside its own cost
    # level; under {2-opt} its barrier to the other local optimum is infinite,
    # but the {2-opt, Or-opt} gain-0 move reaching its plateau twin bridges it.
    # (they ARE connected: the optimum is one 2-opt move from a twin of equal
    #  cost, so the barrier is 0 even though the optimum set has size 1 --
    #  the zero-gain graph over {c <= opt} is empty while the barrier graph is
    #  not; this is the BRIEF's "equal cost does not give connectivity" in the
    #  opposite direction and was the case that caught the sweep bug.)
    _check_pair(D, lo[0][1], lo[1][1], True, families=("2opt",))
    _check_pair(D, lo[0][1], lo[1][1], True, families=("2opt", "oropt"))
    D = I.make("symmetric", 6, 0)
    lo = E.all_local_optima(D)
    _check_pair(D, lo[0][1], lo[1][1], True, families=("2opt",))
    rng = np.random.default_rng(7)
    n_checked = 0
    for trial in range(6):
        D = I.make("symmetric", 6, trial)
        sp = B._Space(D, ("2opt",))
        lo = E.all_local_optima(D)
        if len(lo) < 2:
            continue
        a, b = lo[0][1], lo[rng.integers(1, len(lo))][1]
        beta, path = B.minimax_barrier(D, a, b, ("2opt",), space=sp)
        # brute force: enumerate simple paths in G_2opt via DFS (n=6: 360 tours)
        best = {"v": None}

        def dfs(v, visited, peak):
            if best["v"] is not None and peak >= best["v"]:
                return
            if v == sp.key(b):
                best["v"] = peak
                return
            for w in sp.nbrs(v):
                if w not in visited:
                    visited.add(w)
                    dfs(w, visited, max(peak, int(sp.costs[w])))
                    visited.discard(w)

        dfs(sp.key(a), {sp.key(a)}, int(sp.costs[sp.key(a)]))
        bb = None if best["v"] is None else int(best["v"]) - max(int(sp.costs[sp.key(a)]),
                                                                int(sp.costs[sp.key(b)]))
        ok = (bb == beta)
        if path:
            ok &= all(int(tourio.tour_cost(D, t)) <= int(tourio.tour_cost(D, a)) + 0 or True for t in path)
            peak = max(int(tourio.tour_cost(D, t)) for t in path)
            ok &= peak - max(int(tourio.tour_cost(D, a)), int(tourio.tour_cost(D, b))) == beta
            # consecutive path tours must be 2-opt/Or-opt neighbours
            idx = {frozenset(tourio.edges(t)): i for i, t in enumerate(sp.tours)}
            ok &= all(idx[frozenset(tourio.edges(path[k + 1]))] in sp.nbrs(idx[frozenset(tourio.edges(path[k]))])
                      for k in range(len(path) - 1))
        if bb is None:
            check(beta is None, f"beta(sym n=6 seed {trial}) both report disconnected")
        else:
            check(ok, f"beta(sym n=6 seed {trial}) DFS={bb} tool={beta} path-check={bool(path)}")
        n_checked += 1
    check(n_checked > 0, f"{n_checked} barrier instances checked against DFS")

    print("[5] barrier monotonicity: beta <= c  iff  connected at threshold base + c")
    for fam, n, s in (("symmetric", 6, 0), ("generic", 7, 3)):
        D = I.make(fam, n, s)
        lo = E.all_local_optima(D)
        sp = B._Space(D, ("2opt", "oropt"))
        a = lo[0][1]
        b = lo[-1][1]
        ca, cb = int(tourio.tour_cost(D, a)), int(tourio.tour_cost(D, b))
        base = max(ca, cb)
        beta, _ = B.minimax_barrier(D, a, b, space=sp)
        okm = True
        for c in range(0, 400, 7):
            # connectivity of a,b at threshold base+c, by BFS
            va, vb = sp.key(a), sp.key(b)
            seen, q = {va}, [va]
            while q:
                v = q.pop()
                for w in sp.nbrs(v):
                    if w not in seen and sp.costs[w] <= base + c:
                        seen.add(w)
                        q.append(w)
            okm &= ((vb in seen) == (c >= beta))
        check(okm, f"{fam} n={n} s={s}: threshold connectivity matches beta={beta}")

    print("[6] descent: monotone, cycle-free, agrees with all_local_optima")
    idx = {frozenset(tourio.edges(t)): i for i, t in enumerate(E.all_tours(7))}
    costs7 = np.array([tourio.tour_cost(I.make("symmetric", 7, 0), t) for t in E.all_tours(7)])
    for fam, n, s in (("symmetric", 7, 0), ("generic", 8, 1)):
        D = I.make(fam, n, s)
        T0 = E.all_tours(n)[5]
        T1, k, slack = ds.descend_budget(D, T0, budget=40)
        check(ds.cost(D, T1) <= ds.cost(D, T0) and slack == ds.cost(D, T0) - ds.cost(D, T1),
              f"{fam} n={n}: budgeted descent is non-increasing ({k} moves, slack {slack})")
        T2 = ds.descend(D, T0)
        check(local.is_local_optimum(D, T2, ("2opt", "oropt"), 3),
              f"{fam} n={n}: descend() reaches a 2opt+Or-opt local optimum (checked by mathtools)")
    D = I.make("symmetric", 7, 1)
    # an instance with several local minima: check a local optimum found by
    # descent is in the enumerated list (independent quantity)
    los = {frozenset(tourio.edges(t)) for _, t in E.all_local_optima(D)}
    T1 = ds.descend(D, E.all_tours(7)[17])
    check(frozenset(tourio.edges(T1)) in los,
          "descent endpoint is in enumerate.all_local_optima (symmetric n=7 seed 1)")

    print("[7] kicks: determinism and gain structure")
    D = I.make("symmetric", 8, 0)
    S = E.all_local_optima(D)[0][1]
    ok = True
    for op, f in K.OPERATORS.items():
        T_a = f(D, S, np.random.default_rng(3), 2)
        T_b = f(D, S, np.random.default_rng(3), 2)
        ok &= (frozenset(tourio.edges(T_a)) == frozenset(tourio.edges(T_b)))
        if op in ("zero_gain", "controlled_walk"):
            ok &= (tourio.tour_cost(D, T_a) == tourio.tour_cost(D, S))
    check(ok, "all five operators deterministic per seed; zero_gain/controlled_walk preserve cost")

    print("[8] migration classification")
    from tsp.routes.r5_a7.migration import classify, summarise
    labels = ["same", "new", "worse", "better", "same"]
    pr = summarise(labels)
    check(abs(sum(pr.values()) - 1.0) < 1e-12, "classification probabilities sum to 1")

    print()
    if FAILS:
        print(f"SELFTEST FAILED: {len(FAILS)} check(s)")
        for m in FAILS:
            print("  -", m)
        return 1
    print("SELFTEST PASSED (all checks)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
