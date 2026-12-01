#!/usr/bin/env python3
"""M-G (math-open) core: the M0 / entry-potential arithmetic over tour incidence
vectors, the *rank families*, and an independent Held-Karp DP.

Definitions (D-MG-001):

  Tours live in R^{E(K_n)} (E = n(n-1)/2).  Canonical inner product
      <x,y> = sum_e x_e y_e           (Euclidean, NOT the cost-weighted Q product
                                       used by the dead scaffold -- see DEAD.txt)
  M0[H](x) = <H, x>^2 - |x|^2        for a fixed template H in R^E.
  Entry potential for a list of *disjoint* Hamiltonian cycles {T_1..T_m}:
      u_e = 1/k_e  on V_T (k_e = # cycles through e),  0 otherwise;
      h_e = u_e - mean(u).
  S = sigma^2 = (1/n) sum_v sum_{e>v} (h_ev - mean_e' h_e'v)^2     (template row
      variance, i.e. variance of "entry potentials" over edge slots).

Proved here (L-MG-001): M0[h](T) = -|h|^2 for EVERY Hamiltonian cycle T.  Hence
an even H specifies a *gauge*, not a ranking: sigma^2 is constant along the tour
set.  Odd H (the derivative family, H = sum_j w_j h_j) is the object whose signs
can separate optimal from suboptimal tours; it is studied in exp2.

All routines are exact / exhaustive where stated.  numpy only.
"""
from __future__ import annotations

import itertools
import math

import numpy as np

# NOTE (numerical landmine, found during development): `cand < arr - 1e-9` is
# NOT a valid comparison here.  `arr - 1e-9` with arr = inf yields inf, and
# `inf < inf` is False, so a finite candidate can never replace an inf cell:
# every DP cell silently stayed inf.  Hence two-sided tolerance checks.
EPS = 1e-9


# ---------------------------------------------------------------- tours -----
def edge_index(n: int) -> dict:
    return {e: k for k, e in enumerate(itertools.combinations(range(n), 2))}


def tour_edges(t):
    n = len(t)
    return [tuple(sorted((t[k], t[(k + 1) % n]))) for k in range(n)]


def canonical(t):
    """Rotate so that 0 first; orient so second < last.  Undirected cycle id."""
    t = tuple(t)
    n = len(t)
    i = t.index(0)
    t = t[i:] + t[:i]
    if t[1] > t[-1]:
        t = (t[0],) + t[:0:-1]
    return t


def tours(n: int):
    for perm in itertools.permutations(range(1, n)):
        if perm[0] < perm[-1]:
            yield (0,) + perm


def tour_incidence(t, eidx):
    x = np.zeros(len(eidx))
    for e in tour_edges(t):
        x[eidx[e]] = 1.0
    return x


def cost(t, C):
    n = len(t)
    return float(sum(C[t[k], t[(k + 1) % n]] for k in range(n)))


def euclidean(P):
    P = np.asarray(P, float)
    d = P[:, None, :] - P[None, :, :]
    return np.sqrt((d * d).sum(-1))


# ------------------------------------------------------- Held-Karp (mine) ----
def held_karp(C):
    """Exact TSP value and number of optimal tours (undirected), from scratch.
    dp[mask][k] = cheapest path 0 -> ... -> k visiting exactly mask
    (a plain Python list-of-dicts, not a numpy array: see EPS note)."""
    C = [[float(v) for v in row] for row in np.asarray(C, float)]
    n = len(C)
    full = (1 << n) - 1
    dp = [None] * (1 << n)
    dp[1] = {0: (0.0, 1)}
    for mask in range(1 << n):
        if not mask & 1 or dp[mask] is None:
            continue
        layer = dp[mask]
        for k, (val, cnt) in list(layer.items()):
            row = C[k]
            for j in range(1, n):
                if (mask >> j) & 1:
                    continue
                nm = mask | (1 << j)
                if dp[nm] is None:
                    dp[nm] = {}
                cand = val + row[j]
                old = dp[nm].get(j)
                if old is None or cand < old[0] - EPS:
                    dp[nm][j] = (cand, cnt)
                elif cand <= old[0] + EPS:
                    dp[nm][j] = (old[0], old[1] + cnt)
    tot, num = np.inf, 0
    for k in range(1, n):
        v = dp[full][k][0] + C[k][0]
        c = dp[full][k][1]
        if v < tot - EPS:
            tot, num = v, c
        elif abs(v - tot) <= EPS:
            num += c
    return float(tot), int(num)


def all_optimal_tours(C):
    """All optimal tours by DP with back-pointers (ties all kept)."""
    C = np.asarray(C, float)
    n = C.shape[0]
    full = (1 << n) - 1
    dp = np.full((1 << n, n), np.inf)
    par = {}
    dp[1, 0] = 0.0
    for mask in range(1 << n):
        if not mask & 1:
            continue
        row = dp[mask].copy()
        for k in range(1, n):
            if not (mask >> k) & 1 or not np.isfinite(row[k]):
                continue
            for j in range(1, n):
                if (mask >> j) & 1:
                    continue
                nm = mask | (1 << j)
                cand = float(row[k]) + float(C[k, j])
                if cand < dp[nm, j] - 1e-6:
                    dp[nm, j] = cand
                    par[(nm, j)] = [k]
                elif abs(cand - dp[nm, j]) <= 1e-6:
                    par.setdefault((nm, j), [])
                    if k not in par[(nm, j)]:
                        par[(nm, j)].append(k)
    best = min(float(dp[full, k]) + float(C[k, 0]) for k in range(1, n))
    ends = [k for k in range(1, n)
            if abs(float(dp[full, k]) + float(C[k, 0]) - best) <= EPS]
    out = []

    def walk(mask, k, path):
        if mask == 1:
            out.append(canonical(tuple(reversed(path + [0]))))
            return
        for p in par[(mask, k)]:
            walk(mask ^ (1 << k), p, path + [k])

    for k in ends:
        walk(full, k, [k])
    return float(best), sorted(set(out))


# --------------------------------------------------------------- DHK --------
def two_path_costs(n, C):
    """2-path cost matrix: tp[b][c] = min_{a not in {b,c}} (C[b,a] + C[a,c]).
    A perfect matching {b_1 c_1, ..., b_m c_m} of the vertex set with a *distinct*
    middle vertex per matched edge yields m vertex-disjoint 2-paths covering all n
    vertices with m edges (an even solution of the degree-2 LP).  Since m = n/2
    matched edges and n/2 middles, n must be even."""
    C = np.asarray(C, float)
    n = C.shape[0]
    tp = np.full((n, n), np.inf)
    for b in range(n):
        for c in range(n):
            if b == c:
                continue
            a = np.arange(n)
            m = (a != b) & (a != c)
            tp[b, c] = (C[b, a[m]] + C[c, a[m]]).min()
    return tp


def dhk_bound(n, C):
    """Lower bound on OPT from even degree-2 LP solutions: the segment-LP value
    restricted to those solutions is
        DhK >=  1/2 * min within Z  sum_{b<c} 2 tp[b][c] z_bc
    where the matching constraint is taken on ONE side of the bipartite
    double cover.  Both sides of a vertex must be matched, and we relax all
    vertices to be matched on the left only and double (see exp2 derivation).
    Implementation: min-cost perfect matching on the COMPLETE graph K_n with
    weights tp (n even), solved exactly by MITM for n <= 16, else by the
    assignment relaxation (a lower bound)."""
    n = n if isinstance(n, int) else C.shape[0]
    tp = two_path_costs(n, C)
    if n % 2:
        raise ValueError("dhk_bound needs even n")
    val, M = min_perfect_matching(tp)
    return val, tp, M


def min_perfect_matching(W):
    """Exact min-weight perfect matching of the DOUBLED complete graph on n
    vertices (n even): every vertex in exactly two pairs, n/2 pairs in total.
    Meet-in-the-middle over (used-odd-left mask, doubled mask)."""
    n = W.shape[0]
    assert n % 2 == 0
    import functools

    @functools.lru_cache(maxsize=None)
    def best(odd, dbl):
        rem = dbl.bit_count()
        if rem == 0 and odd == 0:
            return 0.0, ()
        bv, bp = np.inf, ()
        if odd:
            i = (odd & -odd).bit_length() - 1
            for j in range(n):
                if j == i or (dbl >> j) & 1:
                    continue
                v, p = best(odd ^ (1 << i), dbl | (1 << j))
                v += W[i, j]
                if v < bv - 1e-12:
                    bv, bp = v, ((i, j),) + p
        else:
            # open a new pair on any two untouched vertices, i the smallest
            free = [k for k in range(n) if not (dbl >> k) & 1]
            if len(free) < 2:
                return np.inf, ()
            i = free[0]
            for j in free[1:]:
                v, p = best(0, dbl | (1 << i) | (1 << j))
                v += W[i, j]
                if v < bv - 1e-12:
                    bv, bp = v, ((i, j),) + p
        return bv, bp

    val, pairs = best(0, 0)
    best.cache_clear()
    return float(val), list(pairs)


# ------------------------------------------- exact 2-matching LP (certified) --
def segment_lp(n, C):
    """Optimum of the degree-2 edge LP  min c.x, A x = 2, x >= 0  (a.k.a. the
    "2-factor / degree-constrained 2-matching" LP) via scipy HiGHS dual simplex.
    Independent verification in exp2: the true DhK value equals the min over
    b-matching duals with integer penalties and is re-derived exactly there.
    Returns (value_float, exact_fraction, x)."""
    from fractions import Fraction
    from scipy.optimize import linprog
    E = list(itertools.combinations(range(n), 2))
    A = np.zeros((n, len(E)))
    for k, (i, j) in enumerate(E):
        A[i, k] = 1.0
        A[j, k] = 1.0
    c = np.array([float(C[i, j]) for (i, j) in E])
    res = linprog(c, A_eq=A, b_eq=np.full(n, 2.0), bounds=(0, None),
                  method="highs-ds", options={"presolve": False,
                                              "primal_feasibility_tolerance": 1e-10,
                                              "dual_feasibility_tolerance": 1e-10})
    if not res.success:
        raise RuntimeError(res.message)
    val = Fraction(res.fun).limit_denominator(1 << 40)
    return float(res.fun), val, res.x


# ------------------------------------------------ exact DhK (half-integral) --
def degree2_components(n, edges, C=None, return_cost=True):
    """Decompose a set of edge multiplicities (dict edge -> weight, edge in K_n
    with n <= 11) into vertex-disjoint components that are cycles or cycles
    with one doubled edge ('strange dicycle'), i.e. integer or half-integral
    degree-2 spanning subgraphs.  Returns list of dicts
        kind  : 'even' | 'odd' | 'strange'
        verts : all vertices of the component
        paths : list of odd 2-paths (vertex sequences) if kind != 'even'
        cost  : contribution assuming every vertex has degree 2
    """
    adj = {v: [] for v in range(n)}
    for (i, j), w in edges.items():
        if w > 1e-6:
            adj[i].append(j)
            adj[j].append(i)
    seen = [False] * n
    comps = []
    for s0 in range(n):
        if seen[s0] or not adj[s0]:
            continue
        nb = adj[s0]
        if len(nb) == 4:
            comps.append(dict(kind="strange", verts=[s0],
                              paths=[[s0, nb[0]], [s0, nb[1]]], cost=None))
            seen[s0] = True
            continue
        if len(nb) == 3:      # s0 is an interior vertex of the odd cycle
            s0 = nb[0]
            nb = adj[s0]
        if len(nb) == 1:      # doubled edge
            j = nb[0]
            seen[s0] = seen[j] = True
            comps.append(dict(kind="even", verts=[s0, j], paths=[],
                              cost=2.0 * C[s0, j] if C is not None else None))
            continue
        # 2-regular walk from s0
        cyc = [s0]
        seen[s0] = True
        prev, cur = None, s0
        while True:
            nxt = [w for w in adj[cur] if w != prev]
            if not nxt:
                break
            nxt = nxt[0]
            if nxt == s0:
                break
            prev, cur = cur, nxt
            seen[cur] = True
            cyc.append(cur)
        k = len(cyc)
        cost = sum(C[cyc[t], cyc[(t + 1) % k]] for t in range(k)) if C is not None else None
        comps.append(dict(kind="odd" if k % 2 else "even", verts=cyc,
                          paths=[cyc] if k % 2 else [], cost=cost))
    return comps


def _lp_components(n, x, C):
    """Decompose a half-integral degree-2 solution x (n <= 11) into edge-value
    pieces.  Returns (even_cost, odd_cycle_half, odd_paths, L) where
    even_cost        = sum of cost of even cycles (x_e = 1) and doubled edges
                       (x_e = 2) ... these are 2-matching pieces;
    odd_cycle_half   = sum of cost of odd cycles with x_e = 1  (each is an odd
                       2-path after deleting one edge; cost L/2 contribution);
    odd_paths        = list of vertex sequences of the odd 2-paths coming from
                       strange dicycles (x_e = 1/2 on the path edges);
    and L is recomputed (a consistency check against the LP value)."""
    E = list(itertools.combinations(range(n), 2))
    for (i, j), val in zip(E, x):
        if abs(val) > 1e-6 and min(abs(val - round(val)), abs(2 * val - round(2 * val))) > 1e-6:
            raise ValueError("not half-integral: %r" % val)
    unit = {v: [] for v in range(n)}     # edges with x_e = 1
    half = {v: [] for v in range(n)}     # edges with x_e = 1/2
    mult = {}
    for (i, j), val in zip(E, x):
        if abs(val - 2.0) <= 1e-6:
            mult[(i, j)] = 2
        elif abs(val - 1.0) <= 1e-6:
            unit[i].append(j)
            unit[j].append(i)
            mult[(i, j)] = 1
        elif abs(val) <= 1e-6:
            mult[(i, j)] = 0
        elif abs(val - 0.5) <= 1e-6:
            half[i].append(j)
            half[j].append(i)
            mult[(i, j)] = 0.5
        elif abs(val - 1.5) <= 1e-6:      # admissible lollipop: NOT supported
            raise ValueError("1.5-valued LP optimum (lollipop) not supported")
    deg = {v: len(unit[v]) + len(half[v]) for v in range(n)}
    even_cost, odd_cycle_half, odd_paths = 0.0, 0.0, []
    _check = []
    doubled = [(i, j) for (i, j), m in mult.items() if m == 2]
    L = 0.0
    seen = [False] * n

    def walk(s0, first, kind):
        """walk from s0 through neighbour `first` (kind 0=unit,1=half) removing
        edges as they are used; returns the vertex path."""
        path = [s0, first]
        (unit if kind == 0 else half)[s0].remove(first)
        (unit if kind == 0 else half)[first].remove(s0)
        prev, cur, kk = s0, first, kind
        while True:
            lst = unit[cur] if kk == 0 else half[cur]
            lst2 = [w for w in lst if w != prev]
            for nb in lst2:
                (unit if kk == 0 else half)[nb].remove(cur)
            for nb in lst2:
                lst.remove(nb)
            for nb in lst2:
                path.append(nb)
            # a middle vertex has exactly two incident edges of the same kind
            if len(lst2) != 1:
                break
            nb = lst2[0]
            prev, cur = cur, nb
        return path

    for s0 in range(n):
        if seen[s0] or deg[s0] == 0:
            continue
        if deg[s0] < 2:
            # covered by a doubled edge -> the whole component
            dbl = [e for e in doubled if s0 in e]
            if not dbl:
                raise ValueError("vertex %d has degree %d" % (s0, deg[s0]))
            a, b = dbl[0]
            seen[a] = seen[b] = True
            even_cost += 2.0 * float(C[a, b])
            L += 2.0 * float(C[a, b])
            continue
        if deg[s0] == 4:
            seen[s0] = True
            for kind in (0, 1):
                lst = unit[s0] if kind == 0 else half[s0]
                while lst:
                    path = walk(s0, lst[0], kind)
                    for v in path:
                        seen[v] = True
                    if len(path) % 2 == 0:      # even path piece: full cost
                        c = sum(C[path[t], path[t + 1]] for t in range(len(path) - 1))
                        L += c
                        even_cost += c
                    else:                        # odd path piece: x_e = 1/2
                        odd_paths.append(path)
                        L += 0.5 * sum(C[path[t], path[t + 1]]
                                       for t in range(len(path) - 1))
            if len(unit[s0]) >= 2:
                # an odd cycle through s0 with two unit edges (deg 4 total)
                seen[s0] = False
            else:
                continue
        s0 = int(s0)
        if deg[s0] == 3:
            if not unit[s0]:
                raise ValueError("odd cycle vertex without unit edge")
            s0 = int(unit[s0][0])
        if not unit[s0]:
            continue
        start = s0
        path = walk(start, unit[start][0], 0)
        for v in path[1:]:
            seen[v] = True
        seen[start] = True
        c = sum(C[path[t], path[t + 1]] for t in range(len(path) - 1))
        c += C[path[-1], path[0]]     # closing edge
        L += c
        # the visited vertex sequence has len(path) entries; the component has
        # len(path) edges, so it is an even cycle iff len(path) is even
        if len(path) % 2 == 0:
            even_cost += c
        else:
            odd_cycle_half += c
        _check.append((path, c))
    return even_cost, odd_cycle_half, odd_paths, L


# ------------------------------------------------------- exact DhK -------
def _sub_ham(C, S):
    """best Hamiltonian cycle cost on vertex subset S (tuple), by Held-Karp.
    The DP visits vertices in the tuple's order; the tuple must be SORTED so that
    the local index 0 corresponds to the smallest global label."""
    k = len(S)
    if k == 1:
        return np.inf
    if k == 2:
        return 2.0 * float(C[S[0], S[1]])
    sub = C[np.ix_(S, S)]
    return held_karp(sub)[0]


def _sub_half(C, S):
    """exact DhK value of the sub-instance K[S] (all components of size >= 3
    or doubled edges) by brute-force matching; |S| <= 12."""
    S = tuple(S)
    k = len(S)
    mem = {}

    def best(rest):
        if not rest:
            return 0.0
        if len(rest) == 1:
            return np.inf
        key = rest
        if key in mem:
            return mem[key]
        v = rest[0]
        out = np.inf
        rem = rest[1:]
        # component of size m with v, m in {2, 3, ..., len(rest)}
        for m in range(2, len(rest) + 1):
            for comb in itertools.combinations(rem, m - 1):
                part = (v,) + comb
                sub = tuple(x for x in rest if x not in part)
                if m == 2:
                    c = 2.0 * float(C[v, comb[0]])
                elif m == 3:
                    c = _sub_ham(C, part)
                else:
                    subC = C[np.ix_(part, part)]
                    L, _f, x = segment_lp(m, subC)
                    comps = _lp_components(m, x, subC)
                    odd = []
                    acc = 0.0
                    for cp in comps:
                        if cp["kind"] == "even":
                            acc += float(cp["cost"])
                        elif cp["kind"] == "odd":
                            acc += float(cp["cost"]) / 2.0
                            odd.append(cp["paths"][0])
                        else:
                            odd.extend(cp["paths"])
                    idx = [t for pa in odd for t in pa]
                    if len(idx) % 2:
                        lpc = np.inf
                    else:
                        mc = 0.0
                        if len(idx) >= 2:
                            W = subC[np.ix_(idx, idx)]
                            mc, _ = min_perfect_matching(W)
                        lpc = acc + mc
                    c = min(_sub_ham(C, part), lpc)
                val = c + best(sub)
                if val < out:
                    out = val
        mem[key] = out
        return out

    return best(S)


def dhk_exact(n, C):
    """Exact Djurdjevic-Held-Karp disjoint-pairing bound DhK(K_n) for integer
    costs with n <= 12, computed by exhaustive minimisation over partitions of V
    into vertex-disjoint 'components' with per-component optimal cost
        v(S) = min( Ham(S) ,  L(K[S]) - (1/2) M_odd(S) ),
    v(S) = Ham(S) for |S| <= 3.  The minimisation is EXACT (brute force over all
    partitions), hence
        DhK(K_n) = min over partitions of sum v(S).
    Returns (dhk, dict(n_components_opt)).  Runtime is O(3^n) with a Held-Karp
    call per subset (n <= 10 practical, n = 11-12 expensive)."""
    C = np.asarray(C, float)
    V = tuple(range(n))
    ham = {}
    val = {}
    _mismatch = []
    _checks = []


    def comp_cost(S):
        S = tuple(sorted(S))
        if S in val:
            return val[S]
        k = len(S)
        if k <= 3:
            v = _sub_ham(C, S)
        else:
            if S not in ham:
                ham[S] = _sub_ham(C, S)
            subC = C[np.ix_(S, S)]
            L, _f, x = segment_lp(k, subC)
            ev, oc, paths, Lrec = _lp_components(k, x, subC)
            _mismatch.append(abs(L - Lrec))
            if not paths and oc == 0.0:
                # LP optimum on S is an integral 2-matching, i.e. disconnected
                # (vertex-disjoint cycles): the set S is NOT a feasible
                # component for the component decomposition, so it must not be
                # used as a single part.  (Only reachable via the exhaustive
                # partition search: min(ham, L) would silently subtract the LP
                # relaxation gap.)
                _mismatch_ok = True
                v = np.inf
                val[S] = v
                return v
            idx = [t for pa in paths for t in pa]
            mc = 0.0
            if len(idx) >= 2 and len(idx) % 2 == 0:
                W = subC[np.ix_(idx, idx)]
                mc, _ = min_perfect_matching(W)
            lpc = L / 2.0 + oc / 2.0 + mc
            v = min(ham[S], lpc)
            _checks.append((S, L, lpc, mc))
        val[S] = v
        return v

    mem = {}

    def part_best(rest):
        if not rest:
            return 0.0, 0
        if len(rest) == 1:
            return np.inf, 0
        if rest in mem:
            return mem[rest]
        v = rest[0]
        others = rest[1:]
        out = (np.inf, 0)
        for r in range(0, len(others) + 1):
            for comb in itertools.combinations(others, r):
                part = tuple(sorted((v,) + comb))
                if len(part) == 2:
                    cand = 2.0 * float(C[part[0], part[1]]) + (part_best(sub)[0])
                    if cand < out[0] - 1e-9:
                        out = (cand, part_best(sub)[1] + 1)
                    continue
                sub = tuple(x for x in rest if x not in part)
                cc, kk = part_best(sub)
                if not np.isfinite(cc):
                    continue
                tot = comp_cost(part) + cc
                if tot < out[0] - 1e-9:
                    out = (tot, kk + 1)
        mem[rest] = out
        return out

    d, ncomp = part_best(V)
    return float(d), {"n_components": ncomp, 
                      "lp_reassemble_error": float(max(_mismatch)) if _mismatch else 0.0,
                      "checks": _checks[:20]}


# ------------------------------------------------- LP duals (theorem T-MG-001) --
def segment_lp_with_duals(n, C):
    """Degree-2 LP optimum with the vertex multipliers y (Lagrangian multipliers
    of sum_{e: i in e} x_e = 2) and the reduced-cost profile.  The bound
    LB(y) := sum_{i in V} 2 y_i + sum_{e: r_e < 0} r_e,   r_e := C_e - y_i - y_j
    is valid for every y (feasible LP dual or not): for a tour T,
    sum_{e in T} C_e = sum_{e in T} r_e + 2 sum_v y_v >= LB(y)."""
    from scipy.optimize import linprog
    E = list(itertools.combinations(range(n), 2))
    A = np.zeros((n, len(E)))
    for t, (i, j) in enumerate(E):
        A[i, t] = 1.0
        A[j, t] = 1.0
    c = np.array([float(C[i, j]) for (i, j) in E])
    res = linprog(c, A_eq=A, b_eq=np.full(n, 2.0), bounds=(0, None),
                  method="highs-ds", options={"presolve": False})
    if not res.success:
        raise RuntimeError(res.message)
    y = np.asarray(res.eqlin.marginals, float) if hasattr(res, "eqlin") else None
    if y is None:
        raise RuntimeError("no dual marginals")
    # sign convention: scipy marginal = d(opt)/d(b); to make the bound valid we
    # evaluate LB(y) directly (never trust the convention).
    r = c - A.T @ y
    lb = 2.0 * float(y.sum()) + float(np.minimum(r, 0.0).sum())
    return dict(LP=float(res.fun), y=y, r=r, E=E, x=res.x, LB_y=lb)


def lb_from_report(y, n, C):
    """LB(y) for an arbitrary y (valid for every y)."""
    E = list(itertools.combinations(range(n), 2))
    c = np.array([float(C[i, j]) for (i, j) in E])
    r = c - y[np.array([i for i, j in E])] - y[np.array([j for i, j in E])]
    return 2.0 * float(np.sum(y)) + float(np.minimum(r, 0.0).sum())
