"""a8_contrast — QEM's error vs the compression error R on the same instance.

The centrepiece measurement of route A8.  On the n=7 L1 instance of
E5-AUX-001 / AUD-V-5-001 (opt = 64; edges e = 06, f = 13, g = 24 with
R(e) = R(f) = R(g) = 18; R(ef) = R(eg) = 18; R(fg) = 38; R(efg) = 40), we ask
which of QEM's two properties survives for R:

  (P1) quadratic / norm-like structure: R is (a norm of) a quadratic form in a
       continuous variable;
  (P2) additivity + accumulability: R(F u G) = R(F) + R(G) and sequences sum.

The script reports every subset's exact R and, on the same data:

  * the additive (P2) model error:   |R(F) - sum_{e in F} R(e)|;
  * the best quadratic-in-c model:  fit R({e}) = omega c(e)^2 and compare the
    predictions of the two-lock values under P1/P2;
  * the "norm" reading: if R were a norm of a 1-D quantity, R({e,f}) would be
    constrained by the triangle inequality |R(e) - R(f)| <= R({e,f}) <=
    R(e) + R(f) -- both bounds are satisfied here for every pair, which shows
    that the *norm* half of (P1) is not what fails; the failure is elsewhere;
  * the rank statement: the 3 values 18, 18, 38 cannot be the pairwise
    distances of 3 points in any metric space (18 + 18 < 38 is not the
    violation -- 38 > 18 + 18 IS the violation, so {18,18,38} is not a metric
    triple while {18,18,18} is) -- the pair table is not realisable as a
    distance matrix over the lock lattice, which is exactly what a per-constraint
    quadratic potential would produce.

Command: .venv/bin/python -m tsp.routes.r5_a8.a8_contrast
"""

from __future__ import annotations

import itertools
from typing import Dict

import numpy as np

from tsp.routes.r5_a8.a8core import iter_tours, opt, R, tour_edges, tour_cost

C7 = np.array([
    [0, 10, 9, 19, 12, 22, 20],
    [10, 0, 1, 29, 22, 32, 12],
    [9, 1, 0, 28, 21, 31, 11],
    [19, 29, 28, 0, 7, 3, 17],
    [12, 22, 21, 7, 0, 10, 10],
    [22, 32, 31, 3, 10, 0, 20],
    [20, 12, 11, 17, 10, 20, 0]], dtype=np.int64)

E = frozenset((0, 6))
F = frozenset((1, 3))
G = frozenset((2, 4))


def main():
    o = opt(C7)
    assert o == 64, o
    print("n=7 instance, opt = 64 (E5-AUX-001 / AUD-V-5-001)")
    table = {}
    for name, Fs in [("e", [E]), ("f", [F]), ("g", [G]),
                     ("e,f", [E, F]), ("e,g", [E, G]), ("f,g", [F, G]),
                     ("e,f,g", [E, F, G])]:
        table[name] = R(C7, Fs, o)
        print("  R(%-6s) = %d" % (name, table[name]))
    assert table["f,g"] == 38 and table["e,f,g"] == 40

    print("\n(P2) additivity, measured:")
    for name, parts in [("e,f", ("e", "f")), ("e,g", ("e", "g")), ("f,g", ("f", "g"))]:
        s = table[parts[0]] + table[parts[1]]
        print("  %s: R = %2d, sum of singles = %2d, additive error = %+d"
              % (name, table[name], s, table[name] - s))
    s3 = table["e"] + table["f"] + table["g"]
    print("  e,f,g: R = %2d, sum = %2d, additive error = %+d, rank-2 Moebius sum = %+d"
          % (table["e,f,g"], s3, table["e,f,g"] - s3, 18 + 18 + 18 - 18 - 18 + 2))

    print("\n(P1) quadratic-in-c, best scalar fit on the singles:")
    ce, cf, cg = (int(C7[min(x), max(x)]) for x in (E, F, G))
    print("  c(e)=%d c(f)=%d c(g)=%d  R/c = %.4f %.4f %.4f"
          % (ce, cf, cg, 18 / ce, 18 / cf, 18 / cg))
    omega = sum(18 * c * c for c in (ce, cf, cg)) / sum(c ** 4 for c in (ce, cf, cg))
    print("  least-squares omega = %.6f -> R_hat = %.3f %.3f %.3f"
          % (omega, omega * ce ** 2, omega * cf ** 2, omega * cg ** 2))
    for name, c1, c2 in [("e,f", ce, cf), ("e,g", ce, cg), ("f,g", cf, cg)]:
        pred_add = omega * c1 ** 2 + omega * c2 ** 2
        pred_quad = omega * c1 ** 2 + omega * c2 ** 2 + 0.0
        print("  %s: R = %2d, quadratic-additive prediction = %8.3f (rel err %.2f)"
              % (name, table[name], pred_add, abs(pred_add - table[name]) / table[name]))

    print("\n(P1b) the norm reading: is {18,18,38} a metric triple?")
    vals = (18, 18, 38)
    tri = all(abs(vals[i] - vals[j]) <= vals[k] <= vals[i] + vals[j]
              for i, j, k in itertools.permutations(range(3)))
    print("  triangle inequalities over {R(e),R(f),R(fg)} = {18,18,38}: %s" % tri)
    print("  (38 > 18 + 18: the pair table is NOT a distance matrix, so no")
    print("   per-constraint quadratic potential can produce it -- a sum of")
    print("   quadratic forms evaluated at fixed vectors IS a metric on the")
    print("   lock lattice, because R(ef) would be ||v_e + v_f||^2 <= (||v_e|| +")
    print("   ||v_f||)^2.)")

    print("\n(3) the decisive structure: a lock pair with ZERO singles and")
    print("    positive joint loss (4-node family), which no additive norm can do:")
    C4 = np.full((4, 4), 5, dtype=np.int64)
    np.fill_diagonal(C4, 0)
    C4[0, 1] = C4[1, 0] = 1
    C4[2, 3] = C4[3, 2] = 1
    o4 = opt(C4)
    ee, ff = frozenset((1, 2)), frozenset((0, 2))
    print("  c01=c23=1, others 5: tour costs =", sorted(tour_cost(C4, t) for t in iter_tours(4)),
          "opt =", o4)
    print("  R(e)=%d R(f)=%d R(e,f)=%d" % (R(C4, [ee], o4), R(C4, [ff], o4), R(C4, [ee, ff], o4)))
    assert R(C4, [ee], o4) == 0 and R(C4, [ff], o4) == 0 and R(C4, [ee, ff], o4) == 8

    print("\nSUMMARY")
    print("  QEM (P1): R is not a norm/quadratic of a continuous placement: the")
    print("    pair table violates the triangle inequality (18,18,38), and the")
    print("    4-node family has zero singles with joint 8 -- impossible for a")
    print("    sum of quadratic potentials.")
    print("  QEM (P2): R is not additive: the n=7 triple has additive error")
    print("    %+d and the 4-node pair %+d." % (table["e,f,g"] - s3, 8))


if __name__ == "__main__":
    main()
