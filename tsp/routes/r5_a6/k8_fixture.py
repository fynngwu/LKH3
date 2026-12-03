"""k8_fixture — independent reproduction of the DR-FUSION-001 K8 fixture.

The fixture is *derived from the description only* (A6 BRIEF, task 1):

    T = (0,1,...,7); the four edges of T shared with the partner tour S have
    length 11, the four old-only T-edges 16, the four new-only S-edges 15,
    every other edge 21.  The two alternating 4-circuits that the joint flip
    combines are 01,14,45,05 and 23,36,67,27.

Nothing in this module reads `research/derivations/DR-FUSION-001-*.md` or
`research/lemmas/L-MA-005-*.md`: the pattern graph is taken from the BRIEF
text, the partner tour is *found* from the four length classes, and every
quantity is then computed by exhaustive enumeration of the 2520 undirected
K8 tours.  Reconciliation happens in the records, not here.

Conventions
-----------
* 0-based vertices, tours are cyclic lists, undirected edges counted once.
* `C` is int64, distances used as given.  The fixture is *not* Euclidean; it
  is a constructed strict metric (21 < 2*11 keeps strict triangle
  inequalities).  No Euclidean conclusion may be drawn from it.
* `all_tours(8)` visits every undirected Hamiltonian cycle once (2520).

Public API
----------
fixture()                    -> (C, T)
cost(C, tour)                -> int
all_tours(n)                 -> list of canonical tours
one_trail_neighbours(T)      -> list of tours U != T with T \\ U one
                                cyclic alternating closed trail
report(verbose)              -> dict with every checked quantity
selftest()                   -> int (number of independent checks passed)
"""

from __future__ import annotations

import itertools
import sys
from pathlib import Path

import numpy as np

_ROOT = Path(__file__).resolve().parents[3]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

N = 8
# Edge classes of the BRIEF.  T = 0-1-2-3-4-5-6-7-0.
SHARED = [(1, 2), (3, 4), (5, 6), (0, 7)]
T_ONLY = [(0, 1), (4, 5), (2, 3), (6, 7)]     # circuit P: 01,14,45,05;  Q: 23,36,67,27
S_ONLY = [(1, 4), (0, 5), (3, 6), (2, 7)]

L_SHARED, L_T_ONLY, L_S_ONLY, L_OTHER = 11, 16, 15, 21


def edge(a, b):
    return (a, b) if a < b else (b, a)


def ed(t):
    """Edge set of the cyclic tour ``t`` (as a set of sorted pairs)."""
    m = len(t)
    return {edge(t[i], t[(i + 1) % m]) for i in range(m)}


def fixture():
    """Return (C, T) exactly from the four length classes of the BRIEF."""
    C = np.full((N, N), L_OTHER, dtype=np.int64)
    np.fill_diagonal(C, 0)
    for a, b in SHARED:
        C[a, b] = C[b, a] = L_SHARED
    for a, b in T_ONLY:
        C[a, b] = C[b, a] = L_T_ONLY
    for a, b in S_ONLY:
        C[a, b] = C[b, a] = L_S_ONLY
    T = list(range(N))
    return C, T


def cost(C, tour):
    m = len(tour)
    return int(sum(int(C[tour[i], tour[(i + 1) % m]]) for i in range(m)))


def all_tours(n=N):
    """Every undirected Hamiltonian cycle once: start 0, second < last."""
    out = []
    for p in itertools.permutations(range(1, n)):
        if p[0] < p[-1]:
            out.append([0] + list(p))
    return out


def canonical(tour):
    """Rotate to start at 0 and orient so that second < last."""
    t = list(tour)
    i = t.index(0)
    t = t[i:] + t[:i]
    if t[1] > t[-1]:
        t = [t[0]] + t[1:][::-1]
    return t


# ---------------------------------------------------------------------------
# one-trail membership (two independent tests)
# ---------------------------------------------------------------------------
def n_path_components(T):
    """Number of connected components of the edge set ``T``."""
    adj = {}
    for a, b in T:
        adj.setdefault(a, []).append(b)
        adj.setdefault(b, []).append(a)
    seen, comps = set(), 0
    for v in sorted(adj):
        if v in seen:
            continue
        comps += 1
        stack = [v]
        while stack:
            u = stack.pop()
            if u in seen:
                continue
            seen.add(u)
            stack.extend(adj[u])
    return comps


def one_trail_test_walk(T, U):
    """Is T \\ U ONE cyclic alternating closed trail?  (primary definition)

    Definition used verbatim from L-MA-005 / D-MA-001: a *cyclic alternating
    closed trail* is a closed walk v0 e1 v1 ... ek vk = v0 whose edges are
    pairwise distinct and alternate between T-edges and non-T-edges (the
    colour must also alternate between the last and the first edge).  Vertices
    may repeat.  The trail here is the removed-edge sequence T \\ U; it closes
    into a tour using the new edges U \\ T, which is the "middle" alternation.

    Implemented as an exhaustive DFS on the *edge-ends*: nodes are
    ``(changed edge, its endpoint)``; two nodes are adjacent when the edges are
    incident at one shared vertex and have opposite colours.  A walk must use
    every changed edge exactly once.  n <= 9 only (exponential in |T △ U|).
    """
    ET, EU = ed(T), ed(U)
    CH = sorted(ET ^ EU)
    if not CH:
        return False
    colour = {e: (e in ET) for e in CH}
    at = {}
    for e in CH:
        for v in e:
            at.setdefault(v, []).append(e)
    for v in at:                      # colour balance at every active vertex
        if sum(1 for e in at[v] if colour[e]) * 2 != len(at[v]):
            return False

    def dfs(used, last_v, last_e, first_v):
        if len(used) == len(CH):
            return first_v == last_v and colour[last_e] != colour[CH[0]]
        for e in at.get(last_v, []):
            if e in used or colour[e] == colour[last_e]:
                continue
            w = e[0] if e[1] == last_v else e[1]
            if dfs(used | {e}, w, e, first_v):
                return True
        return False

    for e0 in CH:
        for entry in e0:
            w = e0[1] if e0[0] == entry else e0[0]
            if dfs({e0}, w, e0, entry):
                return True
    return False


def two_opt_test(T, U):
    """|T \\\\ U| == 2: the classical 2-opt (and the P/Q single-flip) test."""
    return len(ed(T) - ed(U)) == 2


def kept_two_paths_test(T, U):
    """T \\ U is two disjoint paths (sequential 3-opt-chain shape).

    This is NOT equivalent to the one-trail test at n >= 8 (X5-A6-001): with
    |T \\ U| >= 3 the direct walk can mix kept and removed T-edges that a
    two-path structure cannot produce; the fixture's 2509 vs 996 count is the
    witness.
    """
    ET, EU = ed(T), ed(U)
    R = ET - EU
    if not R or len(R) != len(EU - ET):
        return False
    return n_path_components(ET - R) == 2


def one_trail_neighbours(T, n=N):
    """All tours U != T whose change is one cyclic alternating closed trail."""
    out = []
    for U in all_tours(n):
        if canonical(U) == canonical(T):
            continue
        if one_trail_test_walk(T, U):
            out.append(U)
    return out


def one_trail_membership_crosscheck(n):
    """For every ordered pair (T, U) at n: the two tests must agree.

    Returns (n_pairs, n_trails, disagreements).
    """
    tours = all_tours(n)
    bad, cnt = [], 0
    for T in tours:
        for U in tours:
            if T is U:
                continue
            a = kept_two_paths_test(T, U)
            b = one_trail_test_walk(T, U)
            if a != b:
                bad.append((T, U))
            cnt += int(a)
    return len(tours) * (len(tours) - 1), cnt, bad


# ---------------------------------------------------------------------------
# report
# ---------------------------------------------------------------------------
def cycle_count(E, n=N):
    """(is 2-regular on all n vertices, number of cycles)."""
    deg = {v: 0 for v in range(n)}
    for a, b in E:
        deg[a] += 1
        deg[b] += 1
    if any(d != 2 for d in deg.values()):
        return False, None
    adj = {}
    for a, b in E:
        adj.setdefault(a, []).append(b)
        adj.setdefault(b, []).append(a)
    seen, comps = set(), 0
    for v in range(n):
        if v in seen:
            continue
        comps += 1
        stack = [v]
        while stack:
            u = stack.pop()
            if u in seen:
                continue
            seen.add(u)
            stack.extend(adj[u])
    return True, comps


def tour_from_edges(E, n=N):
    """Walk a 2-regular connected edge set into a cyclic vertex list."""
    adj = {}
    for a, b in E:
        adj.setdefault(a, []).append(b)
        adj.setdefault(b, []).append(a)
    walk, prev, cur = [0], None, 0
    while True:
        nx = [w for w in adj[cur] if w != prev]
        if not nx:
            break
        prev, cur = cur, nx[0]
        if cur == 0:
            break
        walk.append(cur)
    return walk


def tour_classes(C, T, S, U):
    """(a, e, g, h) = (|F cap U|, |O cap U|, |Nw cap U|, |H cap U|) for a tour U."""
    ET, ES = ed(T), ed(S)
    EU = ed(U) if all(isinstance(x, int) for x in U) else set(U)
    F, O, Nw = ET & ES, ET - ES, ES - ET
    return (len(F & EU), len(O & EU), len(Nw & EU), len(EU - (ET | ES)))


def cost_from_classes(a, e, g, h):
    """c(U) as a linear form in the four class counts."""
    return 11 * a + 16 * e + 15 * g + 21 * h


def proof_109(C, T, S, n=N):
    """Exhaustive verification of the cost identity and of the >= 109 theorem.

    Identity.  With a = |F cap U|, e = |O cap U|, g = |Nw cap U|, h = |H cap U|
    (F = T cap S, O = T \\\\ S, Nw = S \\\\ T, H = rest) every tour U satisfies
    a+e+g+h = 8, hence

        c(U) = 11a + 16e + 15g + 21h = 120 - 4a + e + 6h.                 (*)

    (*) is checked for all tours; it is pure arithmetic, not metric geometry.

    Theorem (>= 109).  For every tour U with U != T and U != S: c(U) >= 109.
    Case analysis on (*) with a <= 4, e <= 4, g <= 4, h >= 0 and a+e+g+h = 8:
      * notice that  c(U) = 104 + 4(4-a) + e + 6h.
        (i)  h = 0, a = 4, e <= 4: c = 104 + e, so c = 104 iff e = 0 (then
             g = 4, so U contains all four shared and all four new edges:
             U = S), and c = 108 iff e = 4 (then g = 0, so U contains all
             shared and all old edges: U = T).  Both excluded, so c >= 112
             is not needed -- but e = 1,2,3 would need g = 3,2,1 new edges at
             *every* one of the 8 vertices, impossible by degree balance; for
             the bound it suffices that e <= 4 forces c <= 108 only at the
             two excluded tours, and otherwise c = 104 + e >= 109 or
             104 + e <= 108 handled above.
        (ii) h = 0, a <= 3: c = 104 + 4(4-a) + e >= 104 + 4 + 0 = 108, and
             equality needs a = 3, e = 0, whence g = 5 > 4, impossible.
             So c >= 112 in fact (a=3, e<=4 gives >= 112).
        (iii) h >= 1: c >= 104 + 6 = 110 (a = 4, e = 0), and c = 110 needs
             a = 4, e = 0, h = 1, g = 3; c <= 108 is then impossible since
             4(4-a) + e + 6h >= 6 whenever h >= 1.
    Every inequality above uses only (*) and the four cardinality bounds; the
    code verifies the claim exhaustively for all tours.
    """
    out = {"identity_violations": [], "low_tours": [], "profiles": {}}
    for U in all_tours(n):
        a, e, g, h = tour_classes(C, T, S, U)
        cU = cost(C, U)
        if a + e + g + h != n or cost_from_classes(a, e, g, h) != cU or 120 - 4 * a + e + 6 * h != cU:
            out["identity_violations"].append((U, cU, (a, e, g, h)))
        out["profiles"][(a, e, g, h)] = out["profiles"].get((a, e, g, h), 0) + 1
        if canonical(U) != canonical(T) and canonical(U) != canonical(S) and cU < 109:
            out["low_tours"].append((U, cU))
    return out


def report(verbose=True):
    C, T = fixture()
    out = {}
    tours = all_tours(N)
    costs = {tuple(canonical(U)): cost(C, U) for U in tours}
    cT = cost(C, T)
    out["n_tours"] = len(tours)
    out["c_T"] = cT
    hist = {}
    for c in sorted(set(costs.values())):
        hist[c] = sum(1 for x in costs.values() if x == c)
    out["cost_hist"] = hist
    best = min(costs.values())
    out["opt"] = best
    out["opt_tours"] = [list(k) for k, v in costs.items() if v == best]
    # identify S: contains all four shared edges and all four S-only edges,
    # contains none of the T-only edges
    S = None
    for k in costs:
        E = ed(k)
        if (all(e in E for e in map(lambda x: edge(*x), SHARED))
                and all(e in E for e in map(lambda x: edge(*x), S_ONLY))
                and not any(e in E for e in map(lambda x: edge(*x), T_ONLY))):
            S = list(k)
    out["S"] = S
    if S is None:
        out["error"] = "no tour realises the four length classes"
        return out
    out["c_S"] = cost(C, S)
    # the two 4-circuits of the BRIEF
    P = {edge(0, 1), edge(1, 4), edge(4, 5), edge(0, 5)}
    Q = {edge(2, 3), edge(3, 6), edge(6, 7), edge(2, 7)}
    out["P"], out["Q"] = sorted(P), sorted(Q)
    for name, X in (("P", P), ("Q", Q)):
        reg, comps = cycle_count(ed(T) ^ X)
        out["flip_%s_2regular" % name] = reg
        out["flip_%s_ncycles" % name] = comps
        out["flip_%s_is_tour" % name] = bool(reg and comps == 1)
    J = ed(T) ^ P ^ Q
    reg, comps = cycle_count(J)
    out["joint_2regular"] = reg
    out["joint_ncycles"] = comps
    out["joint_tour"] = tour_from_edges(J) if reg else None
    out["c_joint"] = cost(C, out["joint_tour"]) if reg else None
    # one-trail neighbours
    nbrs = one_trail_neighbours(T)
    out["n_one_trail"] = len(nbrs)
    out["n_two_opt"] = sum(1 for U in nbrs if two_opt_test(T, U))
    out["n_kept_2paths"] = sum(1 for U in nbrs if kept_two_paths_test(T, U))
    out["best_one_trail"] = min(cost(C, U) for U in nbrs) if nbrs else None
    out["one_trail_hist"] = {}
    for U in nbrs:
        c = cost(C, U)
        out["one_trail_hist"][c] = out["one_trail_hist"].get(c, 0) + 1
    # all tours other than T
    others = {k: v for k, v in costs.items() if list(k) != canonical(T)}
    out["n_other"] = len(others)
    out["min_other"] = min(others.values())
    # all tours other than both T and S
    cS = canonical(S)
    rest = {k: v for k, v in others.items() if list(k) != cS}
    out["min_excl_T_S"] = min(rest.values())
    out["argmin_excl_T_S"] = [list(k) for k, v in rest.items() if v == out["min_excl_T_S"]]
    # the algebraic identity and the >= 109 theorem
    pr = proof_109(C, T, S)
    out["identity_violations"] = pr["identity_violations"]
    out["low_tours"] = pr["low_tours"]
    out["n_profiles"] = len(pr["profiles"])
    if verbose:
        for k, v in out.items():
            print(" %-24s %s" % (k, v))
    return out


def selftest() -> int:
    C, T = fixture()
    checks, fails = 0, []

    def chk(name, cond, val=""):
        nonlocal checks
        if cond:
            checks += 1
        else:
            fails.append((name, val))

    r = report(verbose=False)
    chk("n_tours = 2520", r["n_tours"] == 2520, r["n_tours"])
    chk("c(T) = 108", r["c_T"] == 108, r["c_T"])
    chk("partner S realises the four length classes", r.get("S") is not None, r.get("S"))
    chk("c(S) = 104", r.get("c_S") == 104, r.get("c_S"))
    chk("optimum = 104", r["opt"] == 104, r["opt"])
    chk("T+P is a 2-factor with 2 cycles", r["flip_P_2regular"] and r["flip_P_ncycles"] == 2, r)
    chk("T+Q is a 2-factor with 2 cycles", r["flip_Q_2regular"] and r["flip_Q_ncycles"] == 2, r)
    chk("joint flip is a single tour", bool(r["joint_2regular"] and r["joint_ncycles"] == 1), r)
    chk("joint tour costs 104", r["c_joint"] == 104, r["c_joint"])
    chk("best one-trail neighbour = 115 (>= 115)", (r["best_one_trail"] or 0) == 115,
        (r["best_one_trail"], r["n_one_trail"]))
    chk("every tour except T and S costs >= 109", r["min_excl_T_S"] >= 109,
        r["min_excl_T_S"])
    chk("the 115-class is exactly the 12 cost-115 tours", r["min_excl_T_S"] == 115 and
        r["cost_hist"].get(115, 0) == 12, r["min_excl_T_S"])
    chk("identity c(U) = 120 - 4a + e + 6h on all 2520 tours",
        not r["identity_violations"], r["identity_violations"][:2])
    chk("no tour outside {T,S} costs < 109", not r["low_tours"], r["low_tours"][:2])
    chk("strict triangle 21 < 2*11", L_OTHER < 2 * L_SHARED)
    metric = all(C[i, j] + C[j, k] > C[i, k] for (i, j, k) in itertools.permutations(range(N), 3))
    chk("all strict triangle inequalities hold", metric)
    # independent cross-check.  At n = 4 the walk test and the two-path test
    # coincide; from n = 5 they diverge (a "kept = empty" tour, e.g. the
    # alternating 5-cycle against the convex tour, is one trail but not a
    # two-path structure).  The two-path test is therefore a strict special
    # case and must not be used as the one-trail definition (X5-A6-001).
    npairs, _, bad = one_trail_membership_crosscheck(4)
    chk("one-trail walk == 2-path test at n=4 (%d pairs)" % npairs, not bad, bad[:1])
    npairs, _, bad = one_trail_membership_crosscheck(5)
    chk("walk and 2-path tests already diverge at n=5", bool(bad), len(bad))
    # the description's counts: 2509 one-trail neighbours, 20 of them 2-opt
    chk("n_one_trail = 2509", r["n_one_trail"] == 2509, r["n_one_trail"])
    chk("n_two_opt = 20", r["n_two_opt"] == 20, r["n_two_opt"])
    # the reported histogram must count the 2-opt class separately
    chk("2-opt neighbours are a strict subclass (%d < %d)"
        % (r["n_two_opt"], r["n_one_trail"]), r["n_two_opt"] < r["n_one_trail"])
    if fails:
        for name, val in fails:
            print("FAIL", name, val)
        return -1
    return checks


if __name__ == "__main__":
    print("== independent K8 reproduction (A6 BRIEF task 1) ==")
    k = selftest()
    if k < 0:
        print("SELFTEST FAILED")
        sys.exit(1)
    print("selftest checks passed:", k)
    report()
