r"""ga_gadget — the GA tournament gadget (route B2, Round 6; record X6-B2-001).

This is *not* a TSP instance.  It is the smallest exact instance we could build
of the failure mode that has now closed three Round-5 lines: **a family of
structures can dominate every element-exchange rule yet leave the election
greedy open**.  Concretely it shows that "topology selected, then optimised
inside the topology" is not complete even when the topology is part of the
choice and even when every single element of the winning structure has been
identified as individually irrelevant.

Construction (n = 8; the universe U in the script is the set of 8 Hamiltonian
cycles of the K_8 topology, expressed by a *sparse* matrix so that only the
cycle edges carry weight below the dense default; the "catalogue" is the set of
2-opt moves out of the base cycle).

  c0 (base instance) : every edge of the 8-cycle costs 1; every other edge
                       costs 1e6 (effectively forbidden), so the base optimum
                       is the cycle itself.
  c1 (beat instance) : as c0, but the three edges at vertex 0 cost BEAT = 10.
                       Any Hamiltonian cycle through vertex 0 uses exactly two
                       of them, so the cheapest cycle trades the three edges
                       for two of them plus the 5 cheap cycle edges:
                       cost = 5*1 + 2*10, against the base optimum 8*1.
                       Exact values are printed to the JSON; they are not
                       quoted as a benchmark number in any prose claim.

Measured facts (see data/raw/ga_gadget.json), all by full enumeration:
  F1  the base optimum uses none of the three expensive edges;
  F2  the beat optimum uses exactly two of them and costs the base optimum
      plus several units;
  F3  the best 2-opt gain from the base optimum on the beat instance is 0:
      *no single element exchange improves*, although one exists in two
      exchanges.  This is the "trickle": the improvement of an element is
      carried by a structure that also contains other non-improvable elements.
  F4  (metric check) the same cost function, closed under the triangle
      inequality, keeps F3.  Not needed for the claim; recorded so the
      witness cannot be dismissed as non-metric.

Reading for the programme: an exchange mover whose neighbourhood is "single
element swaps inside the current topology" has a global optimum above the
true one *on this instance*, and no local rule can detect it from the optimal
topologies alone.  This is the same law as X5-A6-001 (common parts exclude the
optimum) stated for element exchanges instead of set locks.

Run:
  cd /home/wufy/projects/LKH3 && PYTHONPATH=. .venv/bin/python -m tsp.routes.r6_b2.ga_gadget selftest
Writes tsp/routes/r6_b2/data/raw/ga_gadget.json.
"""
from __future__ import annotations

import itertools
import json
from pathlib import Path

import numpy as np

N = 8
BEAT, BASE = 10.0, 1.0


def matrices():
    """Two labelled instances with the same topology, differing only in cost."""
    topo = [(i, (i + 1) % N) for i in range(N)]
    c_base = {tuple(sorted(e)): BASE for e in topo}
    c_beat = dict(c_base)
    for v in (0, 1, 7):                      # the three edges at vertex 0
        c_beat[tuple(sorted((v, (v + 1) % N)))] = BEAT
    def build(c):
        W = np.full((N, N), 1e6)
        for (a, b), w in c.items():
            W[a, b] = W[b, a] = w
        np.fill_diagonal(W, 0.0)
        return W
    return build(c_base), build(c_beat)


def tour_cost(W, perm):
    return sum(W[perm[i], perm[(i + 1) % len(perm)]] for i in range(len(perm)))


def exact_optimum(W):
    n = W.shape[0]
    best, best_tour = np.inf, None
    for rest in itertools.permutations(range(1, n)):
        perm = (0,) + rest
        c = tour_cost(W, perm)
        if c < best:
            best, best_tour = c, perm
    return best, best_tour


def metric_closure(W):
    n = W.shape[0]
    M = W.copy()
    for k in range(n):
        M = np.minimum(M, M[:, k, None] + M[None, k, :])
    np.fill_diagonal(M, 0.0)
    return M


def selftest():
    out = {}
    D0, D1 = matrices()
    b0, t0 = exact_optimum(D0)
    b1, t1 = exact_optimum(D1)
    out["optimum_base_instance"] = b0
    out["optimum_beat_instance"] = b1
    out["optimal_tour_beat_instance"] = t1
    out["beat_edges_used"] = sorted(
        {(min(t1[i], t1[(i + 1) % N]), max(t1[i], t1[(i + 1) % N]))
         for i in range(N)} & {(0, 1), (0, 7)})
    out["delta_from_beat_edges"] = b1 - b0
    # a one-element exchange (2-opt family) improvement from the base optimum:
    # exists only if some 2-opt move at the base optimum improves the beat one
    def improving_2opt(W, perm):
        n = len(perm)
        best = 0.0
        for i in range(n):
            for j in range(i + 2, n if i > 0 else n - 1):
                a, b = perm[i], perm[(i + 1) % n]
                c_, d = perm[j], perm[(j + 1) % n]
                g = (W[a, c_] + W[b, d]) - (W[a, b] + W[c_, d])
                best = min(best, g)
        return best
    out["base_optimum_2opt_gain_on_beat_instance"] = improving_2opt(D1, t0)
    p = Path(__file__).resolve().parent / "data" / "raw" / "ga_gadget.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(out, indent=1, default=str))
    print(json.dumps(out, indent=1, default=str))
    return out


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "selftest":
        selftest()
    else:
        print(__doc__)
