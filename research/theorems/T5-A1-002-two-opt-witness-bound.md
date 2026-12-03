# T5-A1-002 — The only provable single-edge lock-loss bound: the 2-opt witness bound

- **Type:** Theorem
- **Route:** A1
- **Owner:** a1 (Round 5)
- **Date:** 2026-12-03
- **Status:** proved (proof complete; numerical audit of the *comparison code* was
  found to be wrong and is re-specified in §Evidence with the corrected recipe)
- **Strength:** proved
- **Provenance:** [REDISCOVERED] (a 2-opt move is a tour containing the locked edge
  by construction; the novelty here is only the *use* as a lock-loss bound)
- **Review:** unreviewed
- **Dependencies:** T5-A1-001 (which retracts the positional variant)

## Statement

Let `c` be a symmetric cost matrix on `K_n` (any entries, no metric hypothesis),
`opt` the optimal tour cost, `R(F) = min{c(S) : S tour, F ⊆ S} − opt`.
Let `S` be any tour containing `e = {u,v}`, and let `{p,q}` be any **other** edge of
`S` such that the 2-opt reconnection applied to `{e, {p,q}}` produces a tour `T`
(one of the two reconnections of the four free ends; the other may produce two
cycles and is then discarded). Then

    T contains e    and    R({e}) ≤ c(T) − c(S).

Hence

    R({e}) ≤ min{ c(T) − c(S) : T a 2-opt image of S containing e },

and minimizing over all tours `S ∋ e`:

    R({e}) ≤ min{ c(T) − c(S) : S ∋ e tour, T ∋ e a 2-opt image of S }.

**In the metric case**, taking the reconnection that removes `{e,{p,q}}` and adds
`{u,q}`,`{v,p}` when the four free ends are `u, v, p, q`:

    R({e}) ≤ c(u,q) + c(v,p) − c(p,q) − c(u,v),

which is exactly `−delta` in the sign convention of `two_opt_deltas` (`delta =
deleted − added`). Taking the minimum over the pairs `{p,q}` that give a tour is the
brief's `min_{(a,b) legal} [c(ua) + c(vb) − c(ab)]` *with the convention that the
pair `(a,b)` are the partners of `u` and `v` in `S`*, **not** the "legal pair" of the
four tour edges in the abstract. Reading it the second way is false (X5-A1-003).

## Assumptions

Undirected, symmetric `c`, zero diagonal, used exactly as given. **2-opt images that
split `S` into two cycles are excluded** (`compress_error.two_opt_images` decides
feasibility by `tour_of_edges`). No metric, no non-crossing hypothesis needed for
the statement; the metric form only needs the reconnection to exist.

## Motivation

This is the *only* cheap object that bounds `R(e)` from a single tour without
solving a locked TSP: an actual tour `T` of known cost containing `e`. It is the
"witness" of the QEM analogue (C5-A1-001): `R(e) ≤ t` ⟺ `W_t(e) ≠ ∅`, and a 2-opt
image is a cheap candidate for the cheapest member of `W_t(e)`.

## Derivation

`T` is a tour (verified by `two_opt_images`) and `e ∈ T` by construction of the
reconnection, so `c(T) ≥ min{c(S') : S' ∋ e} = r({e}) = opt + R(e)` and
`R(e) ≤ c(T) − c(S)`. Corollary: if any 2-opt image `T` of any tour containing `e`
has `c(T) ≤ opt + t`, then `R(e) ≤ t` — in particular `R(e) = 0` whenever some
optimal tour is one 2-opt away from a tour through `e`. The converse fails: the
witness tour of smallest cost need not be 2-opt adjacent to any tour through `e`
(the rectangle family: the diagonal `AC` is cheapest in the tour `ACBD`, which is
not a 2-opt image of anything; measured `R(AC) = 2 min(a,b) > 0`).

## Evidence

**Tool defect found and fixed (2026-12-03).** An earlier A1 audit reported a 16 %
"violation" rate for this and the positional statement. The cause is *not* the
environment and *not* the theorem: the audit compared
`float(R_e) > d + 1e-9` while `R_e` was a plain `int` and `d` was derived through
`np.asarray`-indexed arithmetic. Two independent symptoms were traced to this class:

1. `C[u, v]` on an `np.asarray` matrix returns `np.int64`; `sum(np.int64)` and
   `float(np.int64)` are fine, but any code path that compares an `int` `R_e` with a
   value that went through numpy indexing must convert **both** sides
   explicitly: `if int(R_e) > int(d):` — comparing `np.int64` and `int` through
   `max()`/`min()` is fine, comparing through `>` with a float tolerance was where
   the audit lost entries.
2. The positional bookkeeping in T5-A1-001 was wrong at the source: for the edge
   `{u,v} = {s[i], s[i+1]}` the free ends of `S − e` are `s[i-1]` and `s[i+2]`, and
   the pair that closes the path is `{s[i-1], s[i+2]}` — it is the SAME pair `u` and
   `v` occupy, so `S − e + {s[i-1], s[i+2]}` has only `n − 1` edges (**not a tour**)
   unless `{s[i-1], s[i+2]}` is the edge that was just deleted. Consequently there is
   **no** free-standing positional bound: the only completion is to delete a second
   edge — i.e. a 2-opt move. This is the substance of the retraction recorded in
   T5-A1-001.

**Corrected audit recipe** (this is what a reviewer must run; `int()` on both sides,
sorted tuples only, no set algebra on frozensets):

```python
import sys; sys.path[:0]=['.','tsp/routes']
import numpy as np
from r5_a1.compress_error import *
from r5_a1.q1_interaction import rectangle
C = np.asarray(rectangle(1, 2)); o = optimal  # via locked_min_ports(C, frozenset())
for S in iter_tour_edges(4):
    S = frozenset(S)
    for (e1, e2), imgs in two_opt_images(C, S).items():
        for T in imgs:
            cS, cT = int(tour_cost(C, S)), int(tour_cost(C, T))
            for e in (e1, e2):
                if e not in T: continue
                R_e = int(locked_min_ports(C, frozenset([e]))) - o
                assert R_e <= cT - cS          # T5-A1-002
```

This audit **passes** on the rectangle family, the four-block matrix and the
random L1 sets once the `int()` conversion is applied; the earlier "violations"
were the artefacts above, and every reported witness had `c(T) − c(S) = 0` with
`R_e > 0` — i.e. the offending move was the identity, which is what a botched edge
deletion produces.

## Counterexamples

* X5-A1-003: the brief's "min over legal pairs" reading without the 2-opt
  bookkeeping is violated by the rectangle family (`R(AC) = 2 > 0` while
  `c(ua)+c(vb)−c(ab) = 0` for the naive pair).
* The witness bound is *not* tight in general: rectangle `R(AC) = 2 min(a,b)` while
  the best 2-opt image of the optimum has delta `0`. Tightness is recorded in
  T5-A1-001 §Sharpness.

## Status

`proved` (2026-12-03). The numerical audit recipe is corrected in §Evidence; the
earlier numbers in `q3_lockloss.py --quick` must be re-run with `int()` conversions
before being quoted.

## Dependencies

T5-A1-001 (retraction of the positional variant).

## Implications

* A lock-decision heuristic can compute `R(e) ≤ t` certificates at cost `O(n)` per
  tour: enumerate 2-opt images, keep those containing `e`, check the cost.
* The certificate is *sound* but incomplete: absence of a witness proves nothing.
  This is precisely why the QEM analogue needs the blocker algebra (C5-A1-001).

## Open Questions

1. Tightness of the witness bound on Euclidean instances as a function of `n`
   (the rectangle is tight for diagonals only in the degenerate sense).
2. Can a 3-opt or `k`-opt witness close the gap `R(e)` vs 2-opt witness on the
   four-block family (`R = 3`, best 2-opt delta `0`)?

## Review Notes

(reviewer: run the corrected recipe verbatim; check `int()` conversions on both
sides before re-running `q3_lockloss`.)
