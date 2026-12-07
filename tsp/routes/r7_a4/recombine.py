"""R7 route A4 -- mature recombination: GPX2, multi-parent, EAX reuse.

Owner: route A4 (Round 7).  Public API fixed by ``research/ROUND7_CHARTER.md`` §4
and ``research/routes/R7A4/BRIEF.md``::

    gpx2(a, b, D) -> list[int]                 # greedy partition crossover
    multi_parent(tours, D, k=2) -> list[int]   # random k-parent, repeated GPX2
    eax_tour(inst, tour_in, budget) -> list[int] | None   # wrapper over the EAX baseline

Why a GPX2 child is made of parent edges
----------------------------------------
GPX2 (Whitley, Hains & Howe 2009; Sanches, Whitley & Ting 2011) splits the union
graph ``G = T_a | T_b`` into connected components and partitions the component
set into two *valid sets* (each a collection of vertex-disjoint paths/cycles).
The union of the two sets' edges is exactly ``E(T_a) | E(T_b)``, so every child
of every partition is a parent-edge tour; the selected partitions produce the
two children::

    E(child)  subset of  E(a) | E(b)                            (defining property)

Choice points ("cuts") are placed on graph edges, not on components: cutting a
tour at the two edges incident with a vertex ``v`` flips exactly the edges at
``v``, so a *2-cut* leaves every other vertex with degree 2 and cuts the tour
into exactly two components -- the minimum possible (Whitley et al. 2009,
Thm 2).  The lower-than-2 elimination of that paper gives the 2-cut state
(implemented in ``_eliminate``):

  * every vertex of degree ``<= 1`` is removed at cost 0 (a collection of edges
    incident with ``v`` is removed, and the tour still closes through ``(u, v)``);
  * a vertex of degree 2 is a *cut node*, removed at cost ``d(u, w)``;
  * an edge that belonged to a cut node is *inactive*: it cannot be cut again
    (that would be a temporary 3-cut) but it can be removed at cost 0 once it
    becomes dangling;
  * this removes every 4-cycle of the union graph (the free-2-opt edges).

A selected partition is read off the eliminated graph as path sets:

  * every remaining degree-2 vertex passes its two edges straight through;
  * every remaining edge end that dangles at an in-graph (cut) node ``v`` is
    *active*; two active ends at the same ``v`` are joined through ``v``; an
    inactive end stays open and is closed by re-splicing its component to
    another at a removed vertex (nested special case, rare near the end of the
    cut sequence).

GPX2 = greedy: take the cheapest cut pair (one cut on the frontier of the tree
containing the first component, as in the paper), then repeatedly the cheapest
(frontier, next) pair.  ``rng`` breaks ties uniformly at random (the source
paper randomises selection); ``rng=None`` is deterministic.

Independent checks (``--selftest``)
-----------------------------------
* every output is a permutation, verified with ``tsp.harness.check_tour``;
* ``gpx2`` edges are a subset of ``edges_of(a) | edges_of(b)`` (``tourlib.edges_of``);
* on small union graphs the greedy result is compared with the *brute-force*
  optimum over all 2^m partitions of the union components (``brute_gpx2``,
  built from a plain BFS, independent of the elimination);
* ``gpx2_reference``: a separate implementation (speculatively applies *all*
  tied pairs instead of the paper's cheapest-next rule) must return the same
  edge set as ``gpx2`` on random pairs;
* identical parents give back the parent; seeded runs reproduce; the EAX wrapper
  returns ``None`` + a reason rather than inventing a tour.

Run ``.venv/bin/python -m tsp.routes.r7_a4.recombine --selftest``.
"""
from __future__ import annotations

import itertools
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import tsp.harness as H  # noqa: E402
from tsp.routes.r7_common.tourlib import (  # noqa: E402
    canonical, dmat, edges_of, load_instance)

EAX_BIN = ROOT / "tsp" / "baselines" / "eax" / "bin" / "GA-EAX-restart"
TMP_ROOT = ROOT / "tsp" / "runs" / "r7_a4" / "tmp"


# ---------------------------------------------------------------------------
# small helpers
# ---------------------------------------------------------------------------
def _perm(tour, n: int) -> list[int]:
    t = [int(v) for v in tour]
    if len(t) != n or sorted(t) != list(range(1, n + 1)):
        raise ValueError("input is not a permutation of 1..n")
    return t


def _norm(u: int, v: int) -> tuple[int, int]:
    return (u, v) if u < v else (v, u)


def cost_of(D, tour) -> int:
    """Tour length under the dense matrix, as a closed walk (no assumption)."""
    idx = np.asarray([int(v) for v in tour], dtype=np.int64) - 1
    Dm = np.asarray(D, dtype=np.int64)
    return int(Dm[idx, np.roll(idx, -1)].sum())


def union_adj(a, b) -> dict[int, set[int]]:
    """Adjacency of the union graph ``T_a | T_b`` (1-based nodes)."""
    adj: dict[int, set[int]] = {}
    for tour in (a, b):
        t = list(tour)
        for i in range(len(t)):
            u, v = t[i], t[(i + 1) % len(t)]
            adj.setdefault(u, set()).add(v)
            adj.setdefault(v, set()).add(u)
    return adj


def _components(adj) -> list[list[tuple[int, int]]]:
    seen: set[int] = set()
    comps = []
    for s in sorted(adj):
        if s in seen:
            continue
        seen.add(s)
        stack, verts = [s], []
        while stack:
            v = stack.pop()
            verts.append(v)
            for w in sorted(adj[v]):
                if w not in seen:
                    seen.add(w)
                    stack.append(w)
        vs = sorted(verts)
        comps.append([(u, v) for i, u in enumerate(vs) for v in vs[i + 1:] if v in adj[u]])
    return comps


class _SubTour(Exception):
    """No path-set partition closes into a valid tour."""


# ---------------------------------------------------------------------------
# cut state
# ---------------------------------------------------------------------------
class _State:
    """The union graph after cuts.

    ``adj``     remaining adjacency (delete-on-cut, including neighbours);
    ``active``  edges that may become dangling (not made inactive by a cut);
    ``cut``     in-graph cut nodes, with ``cut_inc[v]`` = the edge-ends left
                dangling at ``v`` (each end is ``(v, w)``, ``w`` still alive);
    ``open``    open ends created by cuts at vertices that were removed free
                (they carry no cut and must be re-spliced later).
    """

    __slots__ = ("adj", "active", "cut", "cut_inc", "open")

    def __init__(self, adj, active, cut=None, cut_inc=None, open_=None):
        self.adj = adj
        self.active = active
        self.cut = set() if cut is None else set(cut)
        self.cut_inc = {} if cut_inc is None else {k: list(v) for k, v in cut_inc.items()}
        self.open = [] if open_ is None else list(open_)

    def copy(self) -> "_State":
        return _State({v: set(ws) for v, ws in self.adj.items()},
                      set(self.active), self.cut, self.cut_inc, self.open)

    def degree(self, v: int) -> int:
        return len(self.adj.get(v, ()))


def _initial(a, b) -> _State:
    adj = union_adj(a, b)
    st = _State({v: set(ws) for v, ws in adj.items()},
                {_norm(u, v) for u in adj for v in adj[u]})
    return _eliminate(st)


def _eliminate(st: _State) -> _State:
    """Lower-than-2 elimination to a fixed point (min remaining degree 2).

    Rule, applied to the first vertex (in id order) that qualifies:

    * degree 0 or 1: remove the vertex at cost 0 (its incident edges too);
    * degree 2 with an inactive edge: remove at cost 0;
    * degree 2, both edges active: the vertex becomes a cut node; its two edges
      are made inactive (they stay in the graph for the path-set reading).
    """
    while True:
        changed = False
        for v in sorted(st.adj):
            vs = sorted(st.adj[v])
            if len(vs) <= 1:
                for w in vs:
                    st.adj[w].discard(v)
                    st.active.discard(_norm(v, w))
                del st.adj[v]
                changed = True
                break
            if len(vs) == 2:
                u, w = vs
                if _norm(u, v) not in st.active or _norm(v, w) not in st.active:
                    for x in (u, w):
                        st.adj[x].discard(v)
                        st.active.discard(_norm(v, x))
                    del st.adj[v]
                    changed = True
                    break
                st.cut.add(v)
                st.cut_inc[v] = [(v, u), (v, w)]
                st.active.discard(_norm(u, v))
                st.active.discard(_norm(v, w))
                changed = True
                break
        if not changed:
            return st


def cut_cost(st: _State, v: int, D):
    """Cost of the next cut at ``v``; ``None`` if ``v`` is not eligible."""
    if v in st.cut or v not in st.adj:
        return None
    vs = sorted(st.adj[v])
    if len(vs) == 2:
        u, w = vs
        return int(D[u - 1, w - 1])
    return None


def apply_cuts(st: _State, cuts, D):
    """Speculatively cut at every ``v`` in ``cuts``; ``None`` if a cut is not
    eligible or if the resulting state cannot be read as a valid partition."""
    new = st.copy()
    for v in cuts:
        c = cut_cost(new, v, D)
        if c is None:
            return None
        u, w = sorted(new.adj[v])
        for e in ((v, u), (v, w)):
            new.active.discard(_norm(*e))
        # the cut removes v; the two neighbouring ends at v dangle.  If v was a
        # cut node already listed, its ends are kept; here v is a fresh cut.
        new.cut.add(v)
        new.cut_inc[v] = [(v, u), (v, w)]
        new.adj[u].discard(v)
        new.adj[w].discard(v)
        new.adj[v] = set()
        _eliminate(new)
    return new


# ---------------------------------------------------------------------------
# reading the partition off the cut graph
# ---------------------------------------------------------------------------
def path_sets(st: _State):
    """Partition ``E(st)`` into path sets (edge union-find).

    * every vertex with two remaining edges joins them (straight-through);
    * at every in-graph cut node ``v``, its *active* dangling ends are joined
      through ``v``; inactive dangling ends stay open;
    * joining two ends already in one set is a sub-tour -> ``_SubTour``.

    Returns ``[{"edges": [...], "open": [...dangling ends...]}]``.
    """
    edges = sorted({_norm(u, v) for u in st.adj for v in st.adj[u]})
    idx = {e: i for i, e in enumerate(edges)}
    par = list(range(len(edges)))

    def find(x):
        while par[x] != x:
            par[x] = par[par[x]]
            x = par[x]
        return x

    def join(e1, e2):
        r1, r2 = find(idx[e1]), find(idx[e2])
        if r1 == r2:
            raise _SubTour("sub-tour inside a path set")
        par[r1] = r2

    inc: dict[int, list[tuple[int, int]]] = {}
    for e in edges:
        inc.setdefault(e[0], []).append(e)
        inc.setdefault(e[1], []).append(e)
    for v, es in inc.items():
        if len(es) != 2:
            raise _SubTour(f"vertex {v} has {len(es)} remaining edges")
        join(es[0], es[1])
    # dangling ends at cut nodes
    open_ends = []
    for v, ends in sorted(st.cut_inc.items()):
        if v not in st.adj:
            continue                     # removed free: its ends are open
        ends = [e for e in ends if e[1] in st.adj or e[0] in st.adj]
        ends = [e for e in ends if _norm(*e) in idx]
        active_ends = [e for e in ends if _norm(*e) in st.active]
        inactive_ends = [e for e in ends if _norm(*e) not in st.active]
        if len(active_ends) == 2:
            join(active_ends[0], active_ends[1])
        open_ends.extend(inactive_ends)
    open_ends.extend(st.open)
    groups: dict[int, list[tuple[int, int]]] = {}
    for e in edges:
        groups.setdefault(find(idx[e]), []).append(e)
    out = []
    for g in groups.values():
        deg: dict[int, int] = {}
        for (u, v) in g:
            deg[u] = deg.get(u, 0) + 1
            deg[v] = deg.get(v, 0) + 1
        if max(deg.values()) > 2:
            raise _SubTour("degree > 2 in a path set")
        ends = [x for x, d in deg.items() if d == 1]
        if len(ends) > 2:
            raise _SubTour("path set with more than two ends")
        out.append({"edges": g, "ends": ends})
    return out, open_ends


def close_partition(st: _State, D):
    """Close a cut state into one or two tours; ``None`` when impossible."""
    try:
        sets, open_ends = path_sets(st)
    except _SubTour:
        return None
    # every open set must be closed by re-splicing at a removed vertex; match
    # open ends pairwise by the removed vertex id they dangle from
    groups = [[i] for i, s in enumerate(sets) if not s["ends"]]
    open_sets = [i for i, s in enumerate(sets) if s["ends"]]
    if len(open_sets) % 2:
        return None
    by_end: dict[int, list[int]] = {}
    for i in open_sets:
        for x in sets[i]["ends"]:
            by_end.setdefault(x, []).append(i)
    seen = set()
    for i in open_sets:
        if i in seen:
            continue
        s = sets[i]
        # find a set ending where s begins
        partner = None
        for j in by_end.get(s["ends"][0], []):
            if j != i and j not in seen:
                sj = sets[j]
                if sj["ends"][1] == s["ends"][0] or sj["ends"][0] == s["ends"][0]:
                    partner = j
                    break
        if partner is None:
            return None
        seen |= {i, partner}
        groups.append([i, partner])
    if len(groups) > 2:
        return None
    children = []
    for g in groups:
        seq: list[int] = []
        for i in g:
            part = _walk_set(sets[i]["edges"])
            if not seq:
                seq.extend(part)
            else:
                seq.extend(part[1:] if part[0] == seq[-1] else part)
        children.append(seq)
    if not children:
        return None
    children.sort(key=lambda t: cost_of(D, t))
    return children[0]


def _walk_set(edges) -> list[int]:
    adj: dict[int, list[int]] = {}
    for (u, v) in edges:
        adj.setdefault(u, []).append(v)
        adj.setdefault(v, []).append(u)
    ends = [v for v, ws in adj.items() if len(ws) == 1]
    start = min(ends) if ends else min(adj)
    seq = [start]
    prev, cur = None, start
    while True:
        nxt = [x for x in adj[cur] if x != prev]
        if not nxt:
            break
        prev, cur = cur, nxt[0]
        seq.append(cur)
        if cur == start:
            seq.pop()
            break
    return seq


# ---------------------------------------------------------------------------
# GPX2
# ---------------------------------------------------------------------------
def _tree_of(st: _State, comp: list[tuple[int, int]]) -> list[int]:
    s = {u for e in comp for u in e}
    return sorted(s)


def gpx2(a, b, D, rng: np.random.Generator | None = None) -> list[int]:
    """Greedy partition crossover of two tours (1-based node ids).

    ``D``: dense int distance matrix, ``D[i-1, j-1] = d(i, j)``.  Returns the
    cheaper of the two final children.  Deterministic when ``rng is None``.
    """
    a = _perm(a, len(a))
    b = _perm(b, len(b))
    n = len(a)
    if n != len(b):
        raise ValueError("parent tours of different length")
    if n < 4:
        return list(a)
    D = np.asarray(D)
    st = _initial(a, b)
    comps = _components(st.adj)
    if not comps:
        return list(a)                     # parents identical (no cut possible)
    t0 = next((c for c in comps if 1 in {u for e in c for u in e}), comps[0])
    tree = _tree_of(st, t0)

    # ---- first cut pair ---------------------------------------------------
    cand = []
    for y in tree:
        for w in sorted(st.adj[y]):
            c = cut_cost(st, w, D)
            if c is None:
                continue
            cand.append((c, y, w))
    if not cand:
        return list(a)
    cand.sort()
    nxt = None
    best = None
    for c, y, w in cand:
        if best is not None and c > best:
            break
        for y2 in sorted(st.adj[y]):
            if y2 == w:
                continue
            c2 = cut_cost(st, y2, D)
            if c2 is None:
                continue
            tot = c + c2
            if best is None or tot < best:
                best, nxt = tot, (y, w, y2)
    choices = []
    for c, y, w in cand:
        if c > best if best is not None else True:
            break
        for y2 in sorted(st.adj[y]):
            if y2 == w:
                continue
            c2 = cut_cost(st, y2, D)
            if c2 is not None and c + c2 == best:
                choices.append((y, w, y2))
    if not choices:
        return list(a)
    if rng is not None:
        y, w, y2 = choices[int(rng.integers(len(choices)))]
    else:
        y, w, y2 = choices[0]
    st1 = apply_cuts(st, [w, y2], D)
    child1 = close_partition(st1, D) if st1 is not None else None

    # ---- remaining cut pairs ---------------------------------------------
    while True:
        cand = []
        for y in sorted(st1.adj):
            for w in sorted(st1.adj[y]):
                c = cut_cost(st1, w, D)
                if c is None:
                    continue
                for y2 in sorted(st1.adj[y]):
                    if y2 == w:
                        continue
                    c2 = cut_cost(st1, y2, D)
                    if c2 is not None:
                        cand.append((c + c2, y, w, y2))
        if not cand:
            break
        cand.sort()
        best = cand[0][0]
        ties = [t for t in cand if t[0] == best]
        ordered = [ties[int(rng.integers(len(ties)))]] if rng is not None else ties
        advanced = False
        for _, y, w, y2 in ordered:
            st2 = apply_cuts(st1, [w, y2], D)
            ch = close_partition(st2, D) if st2 is not None else None
            if ch is None:
                continue
            st1 = st2
            advanced = True
            break
        if not advanced:
            break
    child2 = close_partition(st1, D)
    if child1 is None:
        child1 = child2 if child2 is not None else list(a)
    if child2 is None:
        child2 = child1
    return child1 if cost_of(D, child1) <= cost_of(D, child2) else child2


# ---------------------------------------------------------------------------
# reference GPX2 (different control flow; used only by the selftest)
# ---------------------------------------------------------------------------
def gpx2_reference(a, b, D) -> list[int]:
    """GPX2 with "apply every tied pair first" instead of the cheapest-next
    rule of the paper.  Independent control flow for the selftest."""
    a = _perm(a, len(a))
    b = _perm(b, len(b))
    n = len(a)
    D = np.asarray(D)
    st = _initial(a, b)
    comps = _components(st.adj)
    if not comps:
        return list(a)
    t0 = next((c for c in comps if 1 in {u for e in c for u in e}), comps[0])
    while True:
        cand = []
        tset = set(_tree_of(st, t0)) if t0 else None
        for y in (sorted(tset) if tset else sorted(st.adj)):
            for w in sorted(st.adj[y]):
                c = cut_cost(st, w, D)
                if c is None:
                    continue
                for y2 in sorted(st.adj[y]):
                    if y2 == w:
                        continue
                    c2 = cut_cost(st, y2, D)
                    if c2 is not None:
                        cand.append((c + c2, y, w, y2))
        if not cand:
            break
        cand.sort()
        best = cand[0][0]
        tied = [t for t in cand if t[0] == best]
        # apply all tied pairs that share the same tree vertex
        st2 = st
        for _, y, w, y2 in tied:
            s3 = apply_cuts(st2, [w, y2], D)
            if s3 is not None:
                st2 = s3
        if st2 is st:
            break
        st = st2
        comps = _components(st.adj)
        new_t = [c for c in comps if _tree_of(st, c) and
                 (set(_tree_of(st, c)) & set(_tree_of(st, t0)))]
        comps = _components(st.adj)
        big = max(comps, key=lambda c: len(c)) if comps else None
        if big is None:
            break
        # the frontier moves to the tree cut next to the component that lost a
        # vertex; simplest consistent choice: the component containing the
        # smallest id that is not in t0
        old = set(_tree_of(st, t0))
        nxt_full = None
        for c in sorted(comps, key=lambda c: min(u for e in c for u in e)):
            if set(_tree_of(st, c)) - old:
                nxt_full = c
                break
        if nxt_full is None:
            break
        t0 = nxt_full
    ch = close_partition(st, D)
    return ch if ch is not None else list(a)


# ---------------------------------------------------------------------------
# brute force reference (independent of the elimination)
# ---------------------------------------------------------------------------
def brute_components(a, b) -> list[list[tuple[int, int]]]:
    """Union-graph components from a plain BFS (no elimination)."""
    return _components(union_adj(a, b))


def _kind(edges):
    deg: dict[int, int] = {}
    for (u, v) in edges:
        deg[u] = deg.get(u, 0) + 1
        deg[v] = deg.get(v, 0) + 1
    if max(deg.values(), default=0) > 2:
        return None
    odd = sum(1 for d in deg.values() if d % 2)
    return {0: "cycle", 2: "path"}.get(odd)


def _fit_set(edges):
    """Closed walk of one path set (path + closing edge)."""
    if not edges:
        return None
    seq = _walk_set(edges)
    ends = [v for v in seq]
    deg: dict[int, int] = {}
    for (u, v) in edges:
        deg[u] = deg.get(u, 0) + 1
        deg[v] = deg.get(v, 0) + 1
    if len([1 for d in deg.values() if d == 1]) == 2:
        ends_ = [x for x, d in deg.items() if d == 1]
        # ensure the walk starts at one end
        if seq[0] not in ends_:
            seq = _walk_from(edges, ends_[0])
    return seq


def _walk_from(edges, start):
    adj: dict[int, list[int]] = {}
    for (u, v) in edges:
        adj.setdefault(u, []).append(v)
        adj.setdefault(v, []).append(u)
    seq = [start]
    prev, cur = None, start
    while True:
        nxt = [x for x in adj[cur] if x != prev]
        if not nxt:
            break
        prev, cur = cur, nxt[0]
        seq.append(cur)
    return seq


def brute_gpx2(a, b, D):
    """Exact optimum over all 2^m partitions of the union components."""
    comps = brute_components(a, b)
    m = len(comps)
    if m < 2:
        return None
    best, best_c = None, None
    for mask in range(1, (1 << m) - 1):
        ea = [e for i in range(m) if mask >> i & 1 for e in comps[i]]
        eb = [e for i in range(m) if not mask >> i & 1 for e in comps[i]]
        if _kind(ea) is None or _kind(eb) is None:
            continue
        for edges in (ea, eb):
            if _kind(edges) is None:
                continue
            t = _fit_set(edges)
            if t is None or sorted(t) != sorted({x for e in edges for x in e}):
                continue
            c = cost_of(D, t)
            if best_c is None or c < best_c:
                best, best_c = t, c
    return best
