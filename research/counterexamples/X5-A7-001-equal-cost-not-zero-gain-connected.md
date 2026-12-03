# X5-A7-001 — Equal cost does not imply zero-gain connectivity: two optimal tours three edges apart with no zero-gain 2-opt path

- **Type:** Counterexample
- **Route:** A7 (Round 5)
- **Owner:** a7
- **Date:** 2026-12-03
- **Status:** verified (exhaustive over all tours at n = 9)
- **Strength:** numerical (exact integer tour costs, complete enumeration)
- **Provenance:** [ORIGINAL]
- **Review:** unreviewed
- **Dependencies:** E5-A7-001 (census), T5-A7-001 (barrier), D-D-005 (barrier convention)

## Statement

There is an integer symmetric instance, `instances.make("symmetric", 9, seed=0)`,
with exactly two optimal tours

    a = [0, 1, 3, 8, 6, 5, 2, 7, 4]      c(a) = 40238
    b = [0, 1, 6, 3, 8, 5, 2, 7, 4]      c(b) = 40238

such that

1. `a` and `b` are separated by **3 edges** (`|A Δ B| = 6`, 2-opt distance 3;
   they share 6 of 9 edges) — they are close in the tour space;
2. the zero-gain 2-opt graph on `{c ≤ 40238}` consists of **two isolated
   vertices**, i.e. no move of 2-opt keeps the cost at 40238 from either;
3. nevertheless `β_{2-opt}(a,b) = 8`: the minimax path is
   `a (40238) → [0,1,8,3,6,5,2,7,4] (40246) → b (40238)`;
4. a single **Or-opt** move takes `a` to `b` at zero gain,
   `β_{Or-opt}(a,b) = β_{2-opt,Or-opt}(a,b) = 0`.

Refuted statement: *"equal cost implies connectivity in the zero-gain 2-opt graph"*
and, more precisely, *"2-opt suffices to walk the near-equivalence class"*.

## Assumptions

`instances.py` `symmetric` family: coincident clusters of integer points closed
under an exact integer reflection `x → S − x`, rounded Euclidean distances, **no
tolerance anywhere** (all costs are exact `int`).  n = 9 ⇒ 20160 tours, all
enumerated.

## Motivation

The BRIEF's explicit warning — *do not assume equal cost implies connectivity* —
and the Round-4 claim (E4-RE-002) that OPT Δ LKH-LS is a "near-zero-cost plateau".
This witness shows the plateau can be **two isolated points** in the 2-opt graph
while being one step apart in the Or-opt graph.

## Derivation

Hand verification, performed and recorded here:

- Edge sets (as unordered pairs, `tourio.edges`):
  `a` = `{0,1} {0,4} {1,3} {2,5} {2,7} {3,8} {4,7} {5,6} {6,8}`;
  `b` = `{0,1} {0,4} {1,6} {2,5} {2,7} {3,6} {3,8} {4,7} {5,8}`.
  Shared: **6 of 9**, so the symmetric difference is `|A Δ B| = 6` edges —
  the two optima sit at 2-opt distance 3 (`symdiff / 2`).
- Both cost 40238: checked by `tourio.tour_cost` on the exact integer matrix.
- Isolated in the 2-opt zero-gain graph: **all 27** 2-opt moves from `a` have
  strictly positive gain (exhaustive `local.two_opt_gain` scan, zero
  non-positive moves); likewise all 27 from `b`.
- β = 8: the tour `[0,1,8,3,6,5,2,7,4]` is a 2-opt neighbour of both `a` and `b`,
  at cost 40246; no walk of cost ≤ 40238 joins them, hence the bottleneck is
  40246 − 40238 = 8.

## Evidence

```
PYTHONPATH=. .venv/bin/python -c "
import numpy as np
from tsp.mathtools import enumerate as E, tourio
from tsp.routes.r5_a7 import instances as I, barrier as B, zero_gain as Z
D = I.make('symmetric', 9, 0)
lo = E.all_local_optima(D); a, b = lo[0][1], lo[1][1]
print([c for c,_ in lo])                      # [40238, 40238]
print(Z.analyse_entry(D, 40238, ('2opt',))['components'])   # [1, 1]
print(Z.analyse_entry(D, 40238, ('oropt',))['components'])  # [2]
for f in (('2opt',), ('oropt',)):
    print(f, B.minimax_barrier(D, a, b, f, space=B._Space(D, f)))"
```

produces `[40238, 40238]`, `[1, 1]`, `[2]`, `(8, [a, 40246-tour, b])`,
`(0, [a, b])`.

Census row (E5-A7-001), `symmetric n=9`: `E2 comps 2/2 4/2 2/2`, `EO comps
2/1 4/1 2/1` — the `2/2 → 2/1` transition is this witness.

## Counterexamples

This record *is* the counterexample piece.  It also documents a live caveat for
the successor: in the same family, 3 of the 4 `symmetric n=9` census instances
have 2-opt-disconnected optimum sets, so the phenomenon is **the rule, not an
exception**, in that family at that size.

## Status

Verified, exhaustive at n = 9, exact integers.

## Scope

Euclidean rounded, integer coordinates, coincident-cluster family, n = 9.  Does
not generalise to TSPLIB-rounded or Manhattan distances without re-measurement.

## Relation to prior work

E-MD-001/E-MD-002 (Round 3) studied barrier heights between 2-opt *basins* and
found 78% of pairs directly connected; that was over the whole tour space, not
restricted to a cost level.  This witness is the level-restricted statement and
is compatible: broad connectivity does not imply level connectivity.

## Next concrete action

Search n = 10..12 for a witness with `β_{2-opt} ≥ 2` and a *third* optimum, which
would show the optimum set of a single instance splitting into three or more
2-opt components (prediction of the follow-up conjecture).
