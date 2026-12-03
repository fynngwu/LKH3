"""altgraph — alternating-cycle structure of a two-tour difference and its
dependency graph.

Setting.  ``T`` is a tour, ``D ⊆ E`` a set of "new" edges of the same size as
the removed set ``R = T \\\\\\\\ D``... more precisely we work with a pair (T, U) of
tours and the symmetric difference ``D = T △ U``, split into
``R = T \\\\\\\\ U`` (removed) and ``A = U \\\\\\\\ T`` (added).

Alternating cycles.  Following the standard LK/EAX convention, an *alternating
cycle* (AB-cycle) is a closed walk whose edges alternate removed / added and
which does not repeat an edge.  The **dependency graph** ``G_dep`` has one
vertex per alternating cycle and an edge between two cycles that share an
edge-end (i.e. meet at a vertex where both use one of the two incidences, or
more simply: share a tour *segment* of T that separates two cycles).

Precisely (A6 NOTES, loop 2), we build ``G_dep`` from the **active segments**:
the vertices of ``G_dep`` are the alternating cycles of the difference, and two
cycles are adjacent iff the rotation system (the union of both tours = the
disjoint union of cycles) puts them on a common *segment* -- equivalently, iff
they share at least one vertex of the union at which the way T and U leave
differs (a "degree-4" vertex of the union).

For a pair of tours the union ``T ∪ U`` decomposes into the alternating cycles
under a chosen transition system; the dependency graph is then the *intersection
graph of cycles*: cycles connected if they share a vertex.  That is the graph
whose treewidth controls how the cycles can be assembled (EAX assembles a set of
edge-disjoint cycles; the assembly is independent given the cycles, so the
treewidth of the intersection graph is the right parameter).

Public API
----------
alternating_cycles(T, U)          -> list of cycles as edge lists
union_components(T, U)            -> number of components of the union graph
dependency_graph(T, U)            -> (cycles, adjacency dict)
census(T, U)                      -> components / cut vertices / treewidth
treewidth(graph, ub)              -> exact treewidth by elimination search
selftest()                        -> number of checks passed
"""

from __future__ import annotations

import itertools
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[3]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from tsp.routes.r5_a6.k8_fixture import ed  # noqa: E402


# ---------------------------------------------------------------------------
# alternating cycles under a transition system
# ---------------------------------------------------------------------------
def transition_systems(T, U):
    """All `2^z` transition systems at the degree-4 vertices of the union.

    z = number of vertices where m(v) = 0, i.e. the two T-edges and the two
    U-edges are all different.  Returns a list of cycle decompositions, each a
    list of cycles, each cycle a list of edges (removed/added alternating).
    """
    ET, EU = ed(T), ed(U)
    R, A = ET - EU, EU - ET
    if not R:
        return [[]]
    # every active vertex: the removed and added edges incident to it
    inc_r, inc_a = {}, {}
    for e in R:
        for v in e:
            inc_r.setdefault(v, set()).add(e)
    for e in A:
        for v in e:
            inc_a.setdefault(v, set()).add(e)
    four = [v for v in inc_r if len(inc_r[v]) == 2 and len(inc_a.get(v, ())) == 2]
    systems = []
    for mask in range(1 << len(four)):
        bit = {v: i for i, v in enumerate(sorted(four))}
        # transition: at each vertex pair each removed edge with one added edge
        nxt = {}
        for v in set(inc_r) | set(inc_a):
            rs = sorted(inc_r.get(v, ()), key=repr)
            as_ = sorted(inc_a.get(v, ()), key=repr)
            if not rs and not as_:
                continue
            if len(rs) != len(as_):
                raise ValueError("unbalanced difference at %d" % v)
            k = 0
            if len(rs) == 2:
                k = (mask >> bit[v]) & 1 if v in bit else 0
            for i, re_ in enumerate(rs):
                ae = as_[i ^ k]
                nxt[(re_, v)] = (ae, v)
                nxt[(ae, v)] = (re_, v)
        # walk: state (edge, entry vertex); traverse edge from entry to the
        # other end, then take the transition there.
        used, cycles = set(), []
        for e0 in sorted(R | A, key=repr):
            for v0 in sorted(e0):
                if (e0, v0) in used:
                    continue
                cyc, cur, seen = [], (e0, v0), set()
                while cur not in seen:
                    seen.add(cur)
                    e, v = cur
                    w = e[1] if e[0] == v else e[0]
                    used.add(cur)
                    used.add((e, w))
                    cyc.append(e)
                    cur = nxt[(e, w)]
                cycles.append(cyc)
        systems.append(cycles)
    return systems


def alternating_cycles(T, U, mask=0):
    """The alternating cycles of one transition system (mask selects the pairing)."""
    return transition_systems(T, U)[mask]


def cycle_vertices(cyc):
    return {v for e in cyc for v in e}


def dependency_graph(T, U, mask=0):
    """Cycles plus adjacency: two cycles are adjacent iff they share a vertex.

    Returns ``(cycles, adj)`` with ``adj[i]`` the sorted list of neighbours.
    """
    cycles = alternating_cycles(T, U, mask)
    vset = [cycle_vertices(c) for c in cycles]
    adj = {i: set() for i in range(len(cycles))}
    for i in range(len(cycles)):
        for j in range(i + 1, len(cycles)):
            if vset[i] & vset[j]:
                adj[i].add(j)
                adj[j].add(i)
    return cycles, {i: sorted(s) for i, s in adj.items()}


# ---------------------------------------------------------------------------
# graph measures
# ---------------------------------------------------------------------------
def components(adj):
    seen, comps = set(), []
    for v in sorted(adj):
        if v in seen:
            continue
        stack, comp = [v], []
        while stack:
            u = stack.pop()
            if u in seen:
                continue
            seen.add(u)
            comp.append(u)
            stack.extend(adj[u])
        comps.append(sorted(comp))
    return comps


def cut_vertices(adj):
    """Articulation points by the standard DFS low-link rule."""
    disc, low, par, cut = {}, {}, {}, set()
    timer = [0]

    def dfs(root):
        stack = [(root, iter(sorted(adj[root])))]
        disc[root] = low[root] = timer[0]
        timer[0] += 1
        children = 0
        while stack:
            u, it = stack[-1]
            advanced = False
            for w in it:
                if w not in disc:
                    par[w] = u
                    disc[w] = low[w] = timer[0]
                    timer[0] += 1
                    if u == root:
                        children += 1
                    stack.append((w, iter(sorted(adj[w]))))
                    advanced = True
                    break
                elif w != par.get(u, None):
                    low[u] = min(low[u], disc[w])
            if not advanced:
                stack.pop()
                if stack:
                    p = stack[-1][0]
                    low[p] = min(low[p], low[u])
                    if p != root and low[u] >= disc[p]:
                        cut.add(p)
        if children > 1:
            cut.add(root)

    for v in sorted(adj):
        if v not in disc:
            dfs(v)
    return sorted(cut)


def treewidth(adj, ub=None, order=None):
    """Exact treewidth by exhaustive elimination-order search (small graphs).

    Returns (tw, elimination_order).  For n <= 12 vertices this is feasible
    with pruning; ``ub`` is an initial upper bound from a greedy order.
    """
    verts = sorted(adj)
    n = len(verts)
    if n == 0:
        return 0, []
    if n <= 1:
        return 0, list(verts)
    gadj = {v: set(adj[v]) for v in verts}
    greedy_w, greedy_o = _greedy_tw(gadj)
    if ub is None or greedy_w < ub:
        ub = greedy_w
    best = [ub, greedy_o]

    def elim(g, remaining, cur_w, order):
        if not remaining:
            if cur_w < best[0]:
                best[0] = cur_w
                best[1] = list(order)
            return
        if cur_w >= best[0]:
            return
        # branch on the vertex; prune by a lower bound (max degree)
        cand = sorted(remaining, key=lambda v: (len(g[v]), v))
        for v in cand[:1] if len(cand) <= 2 else cand[:3]:
            nb = g[v] & remaining
            deg = len(nb)
            g2 = {u: (set(g[u]) & remaining) - {v} for u in remaining if u != v}
            for a, b in itertools.combinations(sorted(nb), 2):
                g2[a].add(b)
                g2[b].add(a)
            # fill edges only if needed
            for u in nb:
                g2[u] |= (nb - {u})
            rem2 = remaining - {v}
            elim(g2, rem2, max(cur_w, deg), order + [v])
            if cur_w >= best[0]:
                return

    # incremental version with a global bound: simpler recursive search
    def rec(g, remaining, cur_w, order):
        if cur_w >= best[0]:
            return
        if not remaining:
            best[0] = cur_w
            best[1] = list(order)
            return
        if cur_w >= best[0]:
            return
        lb = max(len(g[v] & remaining) for v in remaining)
        if max(cur_w, lb) >= best[0]:
            return
        for v in sorted(remaining, key=lambda x: (len(g[x] & remaining), x)):
            if max(cur_w, len(g[v] & remaining)) >= best[0]:
                break
            nb = g[v] & remaining
            rem2 = remaining - {v}
            g2 = {}
            for u in rem2:
                s = (g[u] & rem2) - {v}
                if u in nb:
                    s |= (nb - {u})
                g2[u] = s
            rec(g2, rem2, max(cur_w, len(nb)), order + [v])

    rec({v: set(gadj[v]) for v in verts}, set(verts), 0, [])
    return best[0], best[1]


def _greedy_tw(gadj):
    g = {v: set(adj) for v, adj in gadj.items()}
    rem, w, order = set(g), 0, []
    while rem:
        v = min(rem, key=lambda x: (len(g[x] & rem), x))
        nb = g[v] & rem
        w = max(w, len(nb))
        order.append(v)
        rem -= {v}
        for u in nb:
            g[u] = (g[u] & rem) | (nb - {u})
    return w, order


def census(T, U, tw_limit=10):
    """Dependency-graph census of one tour pair."""
    cycles, adj = dependency_graph(T, U)
    comps = components(adj)
    cut = cut_vertices(adj)
    tw = None
    if len(adj) <= tw_limit:
        tw, _ = treewidth(adj)
    sizes = sorted(len(c) for c in comps)
    return {
        "n_cycles": len(cycles),
        "cycle_sizes": sorted((len(c) for c in cycles), reverse=True),
        "n_components": len(comps),
        "component_sizes": sizes,
        "giant_fraction": sizes[-1] / len(adj) if adj else 0.0,
        "cut_vertices": cut,
        "n_cut": len(cut),
        "tw": tw,
        "adj": adj,
    }


def selftest(verbose=True) -> int:
    checks, fails = [], []

    def chk(name, cond, val=""):
        if cond:
            checks.append(name)
        else:
            fails.append((name, val))

    # --- K8 fixture: two vertex-disjoint alternating 4-circuits -----------
    from tsp.routes.r5_a6.k8_fixture import fixture, report
    C, T = fixture()
    S = report(verbose=False)["S"]
    systems = transition_systems(T, S)
    # the K8 pair has no degree-4 vertex of the union (both alternating
    # cycles are simple and vertex-disjoint), so the transition system is
    # unique and the decomposition is the BRIEF's P and Q.
    chk("K8: exactly 1 transition system (no degree-4 vertex)", len(systems) == 1, len(systems))
    cyc, adj = dependency_graph(T, S, 0)
    chk("K8: 2 alternating cycles", len(cyc) == 2, len(cyc))
    chk("K8: each cycle has 4 edges", all(len(c) == 4 for c in cyc), [len(c) for c in cyc])
    _s = [sorted(tuple(sorted(e)) for e in c) for c in cyc]
    chk("K8: cycles are P and Q of the BRIEF",
        _s == [[(0, 1), (0, 5), (1, 4), (4, 5)], [(2, 3), (2, 7), (3, 6), (6, 7)]], _s)
    chk("K8: dependency graph has no edges (vertex-disjoint)", all(not v for v in adj.values()),
        adj)
    cs = census(T, S)
    chk("K8: 2 components, 0 cut vertices, tw 0", cs["n_components"] == 2 and cs["n_cut"] == 0
        and cs["tw"] == 0, cs)
    # --- a 2-opt move: one cycle, one component
    n6 = 6
    T6 = list(range(n6))
    # a proper 2-opt: remove 0-1 and 3-4, add 0-3 and 1-4
    U = [0, 3, 2, 1, 4, 5]
    chk("2-opt setup removes exactly 2 edges", len(ed(T6) - ed(U)) == 2, ed(T6) - ed(U))
    chk("n=6: a 2-opt neighbour exists", U is not None)
    if U:
        c2, a2 = dependency_graph(list(range(n6)), U)
        chk("2-opt: one cycle", len(c2) == 1, len(c2))
        chk("2-opt: tw 0 (single vertex)", treewidth(a2)[0] == 0)
    # --- treewidth on known graphs: path, cycle, K4
    P = {0: [1], 1: [0, 2], 2: [1, 3], 3: [2]}
    chk("path tw = 1", treewidth(P)[0] == 1, treewidth(P))
    C4 = {0: [1, 3], 1: [0, 2], 2: [1, 3], 3: [0, 2]}
    chk("cycle C4 tw = 2", treewidth(C4)[0] == 2, treewidth(C4))
    K4 = {0: [1, 2, 3], 1: [0, 2, 3], 2: [0, 1, 3], 3: [0, 1, 2]}
    chk("K4 tw = 3", treewidth(K4)[0] == 3, treewidth(K4))
    # --- articulation points
    S5 = {0: [1], 1: [0, 2, 3], 2: [1], 3: [1, 4], 4: [3]}
    chk("cut vertex {1, 3}", cut_vertices(S5) == [1, 3], cut_vertices(S5))
    chk("components of S5 = 1", len(components(S5)) == 1)
    # --- transition-system completeness: every system uses each edge once
    from tsp.routes.r5_a6.contract import _random_instance
    ok = True
    for seed in range(5):
        Cr = _random_instance(7, seed)
        tt = list(range(7))
        for UU in [list(p) for p in itertools.permutations(range(1, 7))][:20]:
            UU = [0] + UU
            for sys_ in transition_systems(tt, UU):
                allE = [e for c in sys_ for e in c]
                if sorted(map(sorted, allE)) != sorted(map(sorted, ed(tt) ^ ed(UU))):
                    ok = False
    chk("every transition system partitions T △ U", ok)
    if fails:
        for name, val in fails:
            print("FAIL", name, val)
        return -1
    return len(checks)


if __name__ == "__main__":
    print("== A6 alternating-cycle dependency graph ==")
    k = selftest()
    if k < 0:
        sys.exit(1)
    print("checks passed:", k)
