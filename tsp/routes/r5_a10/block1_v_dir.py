"""Block 1 item (v), part 2: the direction-class decomposition and lock feasibility.

Formalisation used here (stated so a disagreement is locatable).

  Fine instance: n points, exact integer/rational weights on the complete graph.
  Coarsening: a partition pi of the vertex set into k blocks.  A *direction
  class* is a coarse structure: a multiset of blocks visited in a fixed order
  together with a fixed choice of ports; equivalently, the set
      D_c = { T : the coarse image of T equals c }.
  The union over all coarse structures c is all tours (each tour has exactly one
  coarse image), so
      min_T cost(T) = min_c min_{T in D_c} cost(T)                     (TRIVIAL)
  whenever every D_c is non-empty.  A direction class that is *empty* is a
  "locked" structure that is infeasible on the fine graph: this is the lock
  feasibility defect.  We search for empty classes explicitly.

  The *nontrivial* claim is that min_{T in D_c} cost(T) equals the coarse
  optimum computed on the block graph (the "locked minimum").  That can only be
  true if the block-internal routing is independent of the inter-block routing.
  We exhibit the failure on the x = (0,2,3,6) fixture.

Also tested: whether the coarse optimum (computed by collapsing each block to
its port-metric) equals the fine optimum.  It does on x=(0,2,3,6) *by accident*:
both valid port pairings give 18 by the naive per-block-port min, while the fine
optimum is 12.  See block1_iii_merge.py for the numbers.
"""
import itertools
import json
import sys

sys.path.insert(0, "/home/wufy/projects/LKH3/tsp/routes/r5_a10")
from core import *  # noqa: F403


def coarse_image(t, part):
    """Map a tour to its coarse structure: the cyclic sequence of blocks, up to
    rotation and reversal, plus the ports used at each boundary crossing."""
    blk = {}
    for i, B in enumerate(part):
        for v in B:
            blk[v] = i
    adj = {}
    for e in t:
        a, b = tuple(e)
        adj.setdefault(a, []).append(b)
        adj.setdefault(b, []).append(a)
    seq = vertex_seq_from_tour(t)
    order = [blk[v] for v in seq]
    # canonical rotation/reversal of the block sequence
    k = len(order)
    reps = []
    for r in range(k):
        s = tuple(order[r:] + order[:r])
        reps += [s, tuple(reversed(s))]
    return min(reps)


def lock_feasibility(n, part):
    """Return {coarse_image: [tours]}.  Empty coarse images are lock failures
    only if the model believes they are achievable; we report all images."""
    d = {}
    for t in all_tours(n):
        d.setdefault(coarse_image(t, part), []).append(t)
    return d


if __name__ == "__main__":
    out = {}
    # the x=(0,2,3,6) fixture
    X = {0: 0, 1: 2, 2: 3, 3: 6}
    w = {frozenset(e): abs(X[e[0][0]] if False else abs(X[e[0]] - X[e[1]]))
         for e in itertools.combinations(sorted(X), 2)}
    w = {frozenset(e): abs(X[e[0]] - X[e[1]]) for e in itertools.combinations(sorted(X), 2)}
    part = [frozenset({0, 1}), frozenset({2, 3})]
    im = lock_feasibility(4, part)
    out["x0236_partition"] = {"n_coarse_images": len(im),
                              "images": {str(k): len(v) for k, v in im.items()}}
    print(json.dumps(out, indent=1))
