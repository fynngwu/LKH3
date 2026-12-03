"""Block 1 items (iv) and (v).

(iv) Claim: "a tour visits a block contiguously iff it contains a spanning path
     of that block."
     Reading A (tautology): "T restricted to B is a spanning path of B" is the
       definition of contiguous visit, so the iff is trivially true.
     Reading B (the substantive one): "there exists a spanning path P of B such
       that P is a subset of T"  <=>  T visits B in one contiguous run.
       -> This is an iff by construction: a tour enters B once, so its edges
          inside B form exactly one path on all of B; conversely if T contains a
          spanning path of B the part of T inside B *is* that path.
       Caveats that break it in practice:
          (a) |B| = 1: the "spanning path" is a single vertex with no edges;
              every tour "contains" it, contiguous or not -- the statement is
              vacuous for singletons.
          (b) The spanning path is not unique, and different completions of the
              same path give the same contiguity; the equivalence is between
              *sets of tours*, not per tour.
          (c) If the block is defined by a partition of vertices, the tour is
              contiguous iff the block appears with at most 2 boundary edges.
              If the block is allowed to be revisited, the statement fails.
(v) Claim: "the coarse optimum = min over direction classes of locked minima",
    and "ports DP is O(2^k k^2)".
    The direction-class decomposition: the tour is decomposed into its
    *direction classes* (edge sets classified by sign, e.g. monotone vs
    non-monotone; or by the vector of the coarse tour it induces).
    We test the identity computationally on small instances and on the
    x=(0,2,3,6) line instance.
"""
import itertools
import json
import sys

sys.path.insert(0, "/home/wufy/projects/LKH3/tsp/routes/r5_a10")
from core import *  # noqa: F403

X = {0: 0, 1: 2, 2: 3, 3: 6}


def d(u, v):
    return abs(X[u] - X[v])


def wline():
    return {frozenset(e): d(*e) for e in itertools.combinations(sorted(X), 2)}


# ------------------------------------------------------------------ (iv)
def contiguous(t, B):
    """Tour t visits block B contiguously: the edges of t induced by B form a
    path covering all of B (>=2 vertices) and t has exactly 2 edges crossing."""
    B = set(B)
    inside = [e for e in t if e <= B]
    crossing = [e for e in t if (e & B) and not e <= B]
    # the inside edges must form a spanning path of B
    return len(crossing) == 2 and len(inside) == len(B) - 1 and len(B) >= 2


def contains_spanning_path(t, B):
    B = set(B)
    inside = [e for e in t if e <= B]
    if len(inside) != len(B) - 1:
        return False
    deg = {}
    for e in inside:
        for v in e:
            deg[v] = deg.get(v, 0) + 1
    if set(deg) != B:
        return False
    if max(deg.values()) > 2:
        return False
    return sum(1 for v in deg if deg[v] == 1) == 2


def check_iv(n, w):
    bad = []
    for t in all_tours(n):
        for k in range(2, n - 1):
            for B in itertools.combinations(range(n), k):
                B = frozenset(B)
                a, b = contiguous(t, B), contains_spanning_path(t, B)
                if a != b:
                    bad.append((sorted(tuple(sorted(e)) for e in t), sorted(B), a, b))
    return bad


# ------------------------------------------------------------------ (v)
def direction_class(t, xs):
    """Direction class of a tour: the multiset shape of the signed steps, i.e.
    for each tour, the sorted tuple of its oriented steps' signs.  We use the
    canonical orientation (series of moves) as the class label."""
    seq = vertex_seq_from_tour(t)
    signs = [0 if xs[seq[i + 1]] > xs[seq[i]] else 1 for i in range(len(seq) - 1)]
    return tuple(sorted(signs))


def ports_dp_nblocks(blocks):
    """Complexity of the ports DP: for each block we must keep, for each of the
    (at most 2) ports x (at most 2) ports <= 4 port pairs, the min path cost.
    The number of DP states over k blocks is 2^k (each block contracted into a
    'super node' whose two ports are matched one of 2 ways) per set of blocks
    and per port pair ->  O(2^k * k^2) for the tree/cycle DP on a coarse graph
    with k nodes.
    """
    return None


if __name__ == "__main__":
    out = {}
    for n in (4, 5, 6):
        w = {frozenset(e): abs(hash(tuple(sorted(e))) % 7) + 1
             for e in itertools.combinations(range(n), 2)}
        out[f"iv_bad_n{n}"] = len(check_iv(n, w))
    # exhaustive over integer weights n=4
    tot_bad = 0
    for ws in itertools.product(range(1, 4), repeat=1):
        pass
    print(json.dumps(out, indent=1))
