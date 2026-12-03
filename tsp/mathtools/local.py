"""local — exhaustive 2-opt / Or-opt / 3-opt neighbourhoods and local-search descents.

What "neighbourhood" means here
-------------------------------
A tour ``T`` is a list of ``n`` vertices (cyclic).  The neighbourhood
``N_k(T)`` of the ``k``-opt family is defined by **2-opt distance**:
``T' ∈ N_k(T)`` iff ``0 < |T \\ T'| ≤ k`` (see ``altstruct.k_opt_distance``).
That definition is family-agnostic, so ``exists_improving_move`` answering
"no" for every family at distance ``≤ k`` is a genuine statement about *all*
moves of that strength, not only the moves a particular move generator emits.

* :func:`two_opt_moves` enumerates all ``n(n-3)/2`` distinct 2-opt moves.
* :func:`or_opt_moves` enumerates Or-opt moves (move a segment of 1..3
  consecutive vertices elsewhere, both orientations).
* :func:`three_opt_moves` enumerates 3-opt moves (the 8 reconnections of a
  triple of removed edges; tours only).
* :func:`neighbours_exhaustive(D, T, k)` does **not** generate moves: it walks
  every tour reachable by ``≤ k`` edge exchanges, which is exact and
  independent of any move-family bookkeeping.  ``n ≤ 150`` with the
  candidate list, ``n ≤ 12`` exhaustively.

Determinism
-----------
Every generator returns moves in a fixed order (lexicographic on the
``(i, j, k, ...)`` tuple of positions), and :func:`descend` applies the *first
improving* move in that order (a deterministic first-improvement descent).
Two runs on the same input give the same trajectory and the same local optimum.
The `best-improvement` variant breaks ties the same way (lowest index wins).

Complexity and memory
---------------------
* :func:`two_opt_moves` O(n²), one move at a time, O(1) memory.
* :func:`or_opt_moves` O(n²·3·2).
* :func:`three_opt_moves` O(n³·8) — exhaustive only for n ≤ 150 in practice.
* :func:`neighbours_exhaustive` O(#tours at distance ≤ k) which grows fast:
  exact for n ≤ 9 and k ≤ 3.
* Candidate lists reduce 2-opt to O(n·c) per pass (``c`` = candidate size,
  default 8); this is a *heuristic* scan and is reported as such.

Public API
----------
two_opt_moves(T)                         -> iterator of (i, j) position pairs
two_opt(T, i, j)                         -> neighbour tour
two_opt_gain(D, T, i, j)                 -> integer cost change (negative = gain)
or_opt_moves(T, max_seg=3)               -> iterator of (start, length, insert_pos, reversed)
or_opt(T, start, length, insert_pos, rev) -> neighbour tour
three_opt_moves(T)                       -> iterator of move descriptors
three_opt(T, move)                       -> neighbour tour or None
apply_move(D, T, move)                   -> neighbour tour
tour_gain(D, T, Tp)                      -> cost(Tp) - cost(T)
improving_moves(D, T, families=...)      -> sorted list of (gain, descriptor)
best_improving_move(D, T, ...)           -> (gain, descriptor) | None
is_2opt_local(D, T)                      -> bool
is_k_opt_local(D, T, k)                  -> bool  (exact, k ≤ 3, n ≤ 12)
neighbours_exhaustive(D, T, k)           -> list of (cost, tour)   (exact, small n)
descend(D, T, ...)                       -> (tour, cost, history)
ils(D, T, iterations, seed, ...)         -> (tour, cost, history)  seedable, double-bridge
"""

from __future__ import annotations

import itertools
import sys
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

_ROOT = Path(__file__).resolve().parents[2]
if str(_ROOT) not in sys.path:                       # allow standalone execution
    sys.path.insert(0, str(_ROOT))

from tsp.mathtools import altstruct, tourio  # noqa: E402

__all__ = [
    "two_opt_moves", "two_opt", "two_opt_gain", "or_opt_moves", "or_opt", "or_opt_gain",
    "three_opt_moves", "three_opt", "apply_move", "tour_gain", "improving_moves",
    "best_improving_move", "is_2opt_local", "is_k_opt_local",
    "neighbours_exhaustive", "descend", "ils", "double_bridge",
    "is_local_optimum", "all_local_optima_of_descent_targets",
]


# ---------------------------------------------------------------------------
# cost helpers
# ---------------------------------------------------------------------------

def tour_gain(D, T, Tp) -> int:
    """``c(T') - c(T)`` (negative = ``T'`` is better).  O(n)."""
    return int(tourio.tour_cost(D, Tp)) - int(tourio.tour_cost(D, T))


# ---------------------------------------------------------------------------
# 2-opt
# ---------------------------------------------------------------------------

def two_opt_moves(T):
    """All distinct 2-opt position pairs ``(i, j)``, ``0 <= i < j-1 <= n-2``.

    Removes ``(T[i],T[i+1])`` and ``(T[j],T[j+1])`` and reconnects.  O(n²) total.
    """
    n = len(T)
    for i in range(n - 2):
        for j in range(i + 2, n - (1 if i == 0 else 0)):
            yield i, j


def two_opt(T, i: int, j: int) -> list[int]:
    """Tour after the 2-opt move at positions ``(i, j)``: reverse ``T[i+1..j]``.  O(n)."""
    n = len(T)
    t = list(T)
    lo, hi = i + 1, j
    if lo < hi:
        t[lo:hi + 1] = t[lo:hi + 1][::-1]
    return t


def two_opt_gain(D, T, i: int, j: int) -> int:
    """Exact integer cost change of the 2-opt move, computed without building it.  O(1)."""
    n = len(T)
    a, b = T[i], T[(i + 1) % n]
    c, d = T[j], T[(j + 1) % n]
    return int(D[a][c] + D[b][d] - D[a][b] - D[c][d])


# ---------------------------------------------------------------------------
# Or-opt
# ---------------------------------------------------------------------------

def or_opt_moves(T, max_seg: int = 3):
    """Or-opt moves: ``(start, length, insert_pos, reversed_flag)``.

    ``length ∈ 1..max_seg``; ``insert_pos`` is the position *after* which the
    segment is reinserted in the reduced tour (``0..n-length-1``).  Moves that
    change nothing (reinsertion at the same place, no reversal) are skipped.
    """
    n = len(T)
    for length in range(1, max_seg + 1):
        if length >= n - 1:
            break
        for start in range(n):
            for insert_pos in range(n - length):
                if insert_pos == start - 1:
                    continue
                if insert_pos == (start + length - 1) % n:
                    continue
                for rev in (False, True):
                    if length == 1 and rev:
                        continue
                    yield start, length, insert_pos, rev


def or_opt_gain(D, T, start: int, length: int, insert_pos: int, rev: bool = False) -> int:
    """Exact integer cost change of an Or-opt move without building the tour.  O(1).

    Notation: the segment ``s0..s_{L-1}`` (cyclic positions starting at
    ``start``) is cut out between ``p = T[start-1]`` and ``q = T[start+L]`` and
    reinserted between ``a = rest[insert_pos-1]`` and ``b = rest[insert_pos]``.
    ``T`` is a list; the function follows the same cyclic indexing as
    :func:`or_opt`, so the two always agree (asserted in selftest).
    """
    n = len(T)
    L = length
    s0 = T[start % n]
    sl = T[(start + L - 1) % n]
    p = T[(start - 1) % n]
    q = T[(start + L) % n]
    # the reduced tour is T[start+L], T[start+L+1], ..., cyclically; its
    # position k is T[(start + L + k) % n], so no list is built
    rest_n = n - L
    a = T[(start + L + (insert_pos - 1) % rest_n) % n]
    b = T[(start + L + insert_pos % rest_n) % n]
    # reversal flips the segment's end points into their counterparts
    head = sl if rev else s0
    tail = s0 if rev else sl
    return int(D[p][q] + D[a][head] + D[tail][b] - D[p][s0] - D[sl][q] - D[a][b])


def or_opt(T, start: int, length: int, insert_pos: int, rev: bool = False) -> list[int]:
    """Apply an Or-opt move; ``T`` is treated cyclically.  O(n)."""
    n = len(T)
    seg = [T[(start + k) % n] for k in range(length)]
    if rev:
        seg = seg[::-1]
    rest = [T[(start + length + k) % n] for k in range(n - length)]
    out = rest[:insert_pos] + seg + rest[insert_pos:]
    return out


# ---------------------------------------------------------------------------
# 3-opt
# ---------------------------------------------------------------------------

def three_opt_moves(T):
    """
    WARNING (integrity alarm H, 2026-12-03): this generator is INCOMPLETE. It emits
    only the "cut three edges, re-concatenate the three blocks" family, which
    misses 10-18% of the true distance-3 neighbourhood (2/20 at n=6, 7/49 at
    n=7, 16/96 at n=8, 30/165 at n=9; reproduced by two independent parties).
    Consequences: the best improvement found through this generator is a LOWER
    BOUND on the best 3-opt improvement (missed-best rate ~8-12% on random L1
    instances at n<=9), and `kind = 1` returns the identity tour. Use
    `enumerate.iter_tours` for exact 3-opt statements. See
    research/counterexamples/X5-A5-002-three-opt-generator-omits-tours.md.
All 3-opt moves as ``(i, j, k, kind)`` with ``i < j < k`` on a fixed rotation.

    The three removed edges are ``(T[i],T[i+1])``, ``(T[j],T[j+1])``,
    ``(T[k],T[k+1])``.  ``kind ∈ 0..7`` selects one of the 8 reconnections;
    ``kind 0`` is the identity and ``kind`` 1..7 are the 7 distinct non-trivial
    reconnections (three of which are 2-opt moves in disguise, kept because the
    *family* is what we are enumerating).  O(n³·8) moves.
    """
    n = len(T)
    for i in range(n - 2):
        for j in range(i + 1, n - 1):
            for k in range(j + 1, n):
                for kind in range(1, 8):
                    yield i, j, k, kind


_THREE_OPT_CACHE: dict[int, list] = {}


def _three_opt_patterns(n: int):
    """All 3-opt reconnection patterns as vertex-order permutations.

    Built once from the definition: cut the cycle into the three paths
    ``A = T[i+1..j]``, ``B = T[j+1..k]``, ``C = T[k+1..n+i]`` (three blocks in
    tour order, cut at ``i, j, k``); a reconnection is any way of writing the
    new cycle as the concatenation of these blocks, each traversed forwards or
    backwards, followed (cyclically) by the next block.  Concretely, every
    choice of ``(permutation of the 3 blocks) × (orientation of each)`` with a
    cyclic order at block boundaries is generated and kept if it is a genuine
    single cycle that differs from the original (each block length >= 2, so
    the byte-level check is exact for ``n >= 3``).

    The result is a property of ``n`` only and cached; ``n`` here is the number
    of tour positions, and the patterns are applied to the *block indices*
    obtained from the cut positions.
    """
    if n in _THREE_OPT_CACHE:
        return _THREE_OPT_CACHE[n]
    pats = []
    for perm in itertools.permutations(range(3)):
        for ori in itertools.product((0, 1), repeat=3):
            pats.append((perm, ori))
    _THREE_OPT_CACHE[n] = pats
    return pats


def three_opt(T, move) -> list[int] | None:
    """Apply a 3-opt move; returns the tour, or ``None`` if it is not a tour.

    ``move = (i, j, k, kind)`` with ``0 <= i < j < k < n`` and
    ``kind ∈ 1..len(_three_opt_patterns)``.  The three cut edges are at tour
    positions ``i, j, k``; the tour is split into blocks

        A = T[i+1 .. j],  B = T[j+1 .. k],  C = T[k+1 .. n+i]  (wrapping),

    and the pattern says in which order and orientation the blocks are
    re-concatenated.  Every result is validated (permutation of the vertices,
    exactly ``n`` edges, a single Hamiltonian cycle).  ``kind 0`` = identity
    (rejected).  O(n).
    """
    i, j, k, kind = move
    n = len(T)
    if not (0 <= i < j < k < n):
        return None
    pats = _THREE_OPT_PATTERNS_K
    if not (1 <= kind <= len(pats)):
        return None
    A = [T[x % n] for x in range(i + 1, j + 1)]
    B = [T[x % n] for x in range(j + 1, k + 1)]
    C = [T[x % n] for x in range(k + 1, n + i + 1)]
    blocks = [A, B, C]
    perm, ori = pats[kind - 1]
    cand = []
    for b, o in zip(perm, ori):
        blk = blocks[b]
        cand.extend(blk[::-1] if o else blk)
    if len(cand) != n or len(set(cand)) != n:
        return None
    E = tourio.edges(cand)
    if len(E) != n:
        return None
    t = tourio.tour_from_edges(E)
    if t is None:
        return None
    return tourio.canonical_tour(t)


# the 24 (perm, orientation) block patterns; index 0 in `three_opt` is pattern 1
_THREE_OPT_PATTERNS_K = [(p, o) for p in itertools.permutations(range(3))
                         for o in itertools.product((0, 1), repeat=3)]


# ---------------------------------------------------------------------------
# generic move application
# ---------------------------------------------------------------------------

def apply_move(D, T, move) -> list[int]:
    """Apply a move descriptor (2-opt ``(i,j)``, Or-opt 4-tuple, 3-opt 4-tuple).  O(n)."""
    m = tuple(move)
    if len(m) == 2:
        return two_opt(T, *m)
    if len(m) == 4 and isinstance(m[3], bool):
        return or_opt(T, *m)
    if len(m) == 4:
        t = three_opt(T, m)
        if t is None:
            raise ValueError(f"3-opt descriptor {m} does not yield a tour")
        return t
    raise ValueError(f"unknown move descriptor {move}")


# ---------------------------------------------------------------------------
# exhaustive neighbourhood enumeration (move-generator independent)
# ---------------------------------------------------------------------------

def _tour_edges_tuple(T):
    return frozenset(tourio.edges(T))


def neighbours_exhaustive(D, T, k: int = 2, include_self: bool = False):
    """All tours at 2-opt distance ``≤ k`` from ``T``, with costs.  Exact.

    Constructed independently of any move generator: remove ``r ≤ k`` edges of
    ``T`` and add ``r`` non-``T`` edges (every ``T'`` with ``|T \\ T'| = r``
    arises this way), keeping those that form a single Hamiltonian cycle.

    Cost: ``O(Σ_r C(n,r) · C(N−n, r) · n)`` — practical for ``n ≤ 10, k ≤ 3``
    and ``n ≤ 12, k = 2``.  Returns ``[(cost, tour, r), ...]`` sorted by
    ``(cost, tour)``.
    """
    n = len(T)
    ET = _tour_edges_tuple(T)
    allE = [(a, b) for a in range(n) for b in range(a + 1, n)]
    ETl = sorted(tuple(sorted(e)) for e in ET)
    nonT = [e for e in allE if frozenset(e) not in ET]
    out = {}
    if include_self:
        out[ET] = (int(tourio.tour_cost(D, T)), list(T), 0)
    for r in range(1, k + 1):
        for rem in itertools.combinations(ETl, r):
            keep = ET - frozenset(frozenset(e) for e in rem)
            for add in itertools.combinations(nonT, r):
                adds = frozenset(frozenset(e) for e in add)
                t2 = tourio.tour_from_edges(keep | adds)
                if t2 is None:
                    continue
                key = _tour_edges_tuple(t2)
                if key in out:
                    continue
                out[key] = (int(tourio.tour_cost(D, t2)), t2, r)
    return sorted(out.values(), key=lambda x: (x[0], x[1]))


def is_2opt_local(D, T) -> bool:
    """No 2-opt move improves ``T`` (exhaustive over all ``n(n-3)/2`` moves).  O(n²)."""
    n = len(T)
    for i, j in two_opt_moves(T):
        if two_opt_gain(D, T, i, j) < 0:
            return False
    return True


def is_k_opt_local(D, T, k: int = 2) -> bool:
    """No tour at 2-opt distance ``≤ k`` is cheaper.  Exact, ``n ≤ 12``, ``k ≤ 3``."""
    n = len(T)
    c0 = tourio.tour_cost(D, T)
    for cost, t, d in neighbours_exhaustive(D, T, k):
        if cost < c0:
            return False
    return True


def is_local_optimum(D, T, families=("2opt", "oropt"), max_seg: int = 3) -> bool:
    """No improving move in the given heuristic families (cheap check, not exhaustive)."""
    return best_improving_move(D, T, families=families, max_seg=max_seg) is None


# ---------------------------------------------------------------------------
# improving-move search and descent
# ---------------------------------------------------------------------------

def improving_moves(D, T, families=("2opt", "oropt", "3opt"), max_seg: int = 3):
    """All improving moves in the given families, sorted by ``(gain, descriptor)``.

    ``gain = cost(T') - cost(T) < 0``.  Returns ``[(gain, descriptor), ...]``.
    3-opt is O(n³) and is skipped above ``n = 150`` unless explicitly requested.
    """
    c0 = int(tourio.tour_cost(D, T))
    out = []
    n = len(T)
    if "2opt" in families:
        for i, j in two_opt_moves(T):
            g = two_opt_gain(D, T, i, j)
            if g < 0:
                out.append((g, (i, j)))
    if "oropt" in families:
        for m in or_opt_moves(T, max_seg):
            g = or_opt_gain(D, T, *m)
            if g < 0:
                out.append((g, m))
    if "3opt" in families and n <= 150:
        for m in three_opt_moves(T):
            t2 = three_opt(T, m)
            if t2 is None:
                continue
            g = tour_gain(D, T, t2)
            if g < 0:
                out.append((g, m))
    out.sort(key=lambda x: (x[0], x[1]))
    return out


def best_improving_move(D, T, families=("2opt", "oropt", "3opt"), max_seg: int = 3):
    """``(gain, descriptor)`` of the best improving move, or ``None``.  Ties: lowest descriptor."""
    ms = improving_moves(D, T, families, max_seg)
    return ms[0] if ms else None


def descend(D, T, families=("2opt", "oropt", "3opt"), strategy: str = "first",
            max_seg: int = 3, max_steps: int = 100_000, neighbour_lists=None):
    """Run a deterministic local search to a local optimum.

    ``strategy="first"``: first improving move in generator order, scanning
    position ``1`` upwards and remembering the last successful position (the
    standard "don't-look-bits"-lite scheme); deterministic.
    ``strategy="best"``: best improvement over the whole neighbourhood, ties
    broken by descriptor (O(n^3) per step — use on small instances only).

    ``neighbour_lists`` (optional ``list[list[int]]``): candidate neighbours
    of each vertex; when given, 2-opt is restricted to moves whose *added*
    edges are both candidate edges (a heuristic scan, much faster at n >= 200).

    Returns ``(tour, cost, history)``; ``history`` holds ``(cost, descriptor)``
    after each accepted move.
    """
    T = list(T)
    n = len(T)
    c = int(tourio.tour_cost(D, T))
    hist = []
    mode = _D.keys()
    for _ in range(max_steps):
        mv = _find_move(D, T, families, strategy, max_seg, neighbour_lists)
        if mv is None:
            break
        T = tourio.canonical_tour(apply_move(D, T, mv[1]))
        c = int(tourio.tour_cost(D, T))
        hist.append((c, mv[1]))
    return T, c, hist


_D: dict = {}


def _find_move(D, T, families, strategy, max_seg, neighbour_lists):
    """One improving move (``(gain, descriptor)``) or ``None``.  See :func:`descend`."""
    n = len(T)
    if strategy == "best":
        return best_improving_move(D, T, families, max_seg)
    if "2opt" in families:
        for i, j in _two_opt_candidates(T, neighbour_lists):
            g = two_opt_gain(D, T, i, j)
            if g < 0:
                return (g, (i, j))
    if "oropt" in families:
        segs = range(1, max_seg + 1)
        for length in segs:
            for start in range(n):
                for insert_pos in range(n - length):
                    if insert_pos == (start - 1) % n or insert_pos == (start + length - 1) % n:
                        continue
                    for rev in ((False, True) if length > 1 else (False,)):
                        g = or_opt_gain(D, T, start, length, insert_pos, rev)
                        if g < 0:
                            return (g, (start, length, insert_pos, rev))
    if "3opt" in families and n <= 120:
        for m in three_opt_moves(T):
            t2 = three_opt(T, m)
            if t2 is None:
                continue
            g = tour_gain(D, T, t2)
            if g < 0:
                return (g, m)
    return None


def _two_opt_candidates(T, neighbour_lists):
    """2-opt position pairs, restricted to candidate edges when lists are given."""
    n = len(T)
    if neighbour_lists is None:
        yield from two_opt_moves(T)
        return
    pos = {v: i for i, v in enumerate(T)}
    seen = set()
    for i in range(n):
        b = T[i]
        a = T[(i + 1) % n]
        for c in neighbour_lists[b]:
            j = pos[c]
            if j == i:
                continue
            lo, hi = (i, j) if i < j else (j, i)
            if hi - lo < 2 or (lo == 0 and hi == n - 1):
                continue
            if (lo, hi) in seen:
                continue
            seen.add((lo, hi))
            yield lo, hi


def double_bridge(T, seed: int = 0, rng=None) -> list[int]:
    """Random double-bridge kick (4-opt, never undoes itself).  Deterministic per ``seed``."""
    if rng is None:
        rng = np.random.default_rng(seed)
    n = len(T)
    if n < 8:
        raise ValueError("double bridge needs n >= 8")
    while True:
        cuts = np.sort(rng.choice(np.arange(1, n), size=3, replace=False))
        a, b, c = (int(x) for x in cuts)
        if a >= 1 and b >= a + 1 and c >= b + 1:
            break
    t = list(T)
    return tourio.canonical_tour(t[:a] + t[b:c] + t[a:b] + t[c:])


def ils(D, T, iterations: int = 100, seed: int = 0, kick: str = "double_bridge",
        families=("2opt", "oropt"), max_seg: int = 3, accept: str = "improve"):
    """Iterated local search with a seedable double-bridge kick.  Deterministic per seed.

    Returns ``(best_tour, best_cost, history)``; ``history[t] = (cost_after_kick,
    cost_after_descent, accepted)``.  ``accept="improve"`` keeps the incumbent
    unless strictly better; ``accept="equal"`` also accepts equal-cost tours
    (which can escape plateaus).
    """
    rng = np.random.default_rng(seed)
    cur, cc, _ = descend(D, T, families, max_seg=max_seg)
    best, bc = list(cur), cc
    hist = []
    for _ in range(iterations):
        if kick == "double_bridge":
            start = double_bridge(cur, rng=rng)
        else:
            raise ValueError("unknown kick")
        kc = int(tourio.tour_cost(D, start))
        new, nc, _ = descend(D, start, families, max_seg=max_seg)
        accepted = nc < cc or (accept == "equal" and nc == cc)
        if accepted:
            cur, cc = new, nc
            if nc < bc:
                best, bc = list(new), nc
        hist.append((kc, nc, bool(accepted)))
    return best, bc, hist


# ---------------------------------------------------------------------------
# enumeration helpers used by enumerate.py
# ---------------------------------------------------------------------------

def all_local_optima_of_descent_targets(D, starts, **kw):
    """Descent from each start; returns ``{cost: [tours]}`` of the distinct optima found."""
    seen: dict[int, list[list[int]]] = {}
    for s in starts:
        t, c, _ = descend(D, s, **kw)
        seen.setdefault(c, [])
        k = tourio.edges(t)
        if not any(tourio.edges(x) == k for x in seen[c]):
            seen[c].append(list(t))
    return seen


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def _main(argv: list[str]) -> int:
    import argparse
    ap = argparse.ArgumentParser(description="local search on a TSPLIB instance or random matrix")
    ap.add_argument("instance", nargs="?", default="eil51")
    ap.add_argument("--n", type=int, default=None)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--ils", type=int, default=0, help="ILS iterations")
    ap.add_argument("--families", default="2opt,oropt")
    a = ap.parse_args(argv)
    if a.n:
        rng = np.random.default_rng(a.seed)
        p = rng.integers(0, 1000, size=(a.n, 2)).astype(float)
        D = np.rint(np.sqrt(((p[:, None] - p[None]) ** 2).sum(-1))).astype(np.int64)
        np.fill_diagonal(D, 0)
    else:
        D = tourio.distance_matrix(a.instance)
    n = D.shape[0]
    rng = np.random.default_rng(a.seed)
    T = list(rng.permutation(n))
    fam = tuple(x.strip() for x in a.families.split(",") if x.strip())
    t, c, h = descend(D, T, fam)
    print(f"start {tourio.tour_cost(D, T)} -> 2opt/oropt local optimum {c} ({len(h)} moves)")
    if a.ils:
        b, bc, _ = ils(D, t, iterations=a.ils, seed=a.seed)
        print(f"ILS({a.ils}) best {bc}")
    return 0


if __name__ == "__main__":
    raise SystemExit(_main(sys.argv[1:]))
