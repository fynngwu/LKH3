# R7A3 REPORT — Multi-solution consensus (Prototype C)

**Status:** route instrument (`consensus.py`) did not complete a selftest inside
the round's budget; the census was produced by the Lead from verified LKH tours.
**Record:** `E7-A3-001`. **No numbers from `consensus.py`.**

## Question and answer

Do K independent good solutions share structure that can be frozen into fragments?

* They do — but only where the ensemble is *not* converged: eil101 at 10 s has 5
  distinct optima, 11.5 % mean pairwise symmetric difference, 88 % common edges.
* Where they converge (u1k, c1k, pr1002 at 10 s), the 5 seeds return the *same*
  tour and the consensus fragment system is the whole tour (`m = 1`): zero
  degrees of freedom.
* Building the ensemble costs `K·B`, so the mechanism needs a **5× speedup** at
  equal end-to-end budget; and in the one regime with diversity (u1k, 2 s) the
  consensus has `m = 57` fragments, beyond the exact DP's reach.
* At `B = 1 s` on n = 1000 LKH emits no tour at all, so the most diverse
  affordable regime is not reachable by the warm-up solver.

Consequence in the loop: the `cons` arm DNFs in 11/16 equal-budget cells
(`E7-A9-001`).

## Reproduce
```
OMP_NUM_THREADS=1 taskset -c 20 .venv/bin/python -m tsp.routes.r7_a9.consensus_census
```

## Next block
* `tsp/routes/r7_a3/consensus.py` now **passes its selftest (0 failures)** after
  seven defects were fixed at the end of the round (the hang was a loop over
  isolated vertices in `_chains`; also: chain-walk endpoint handling, cycle
  closure, `set.intersection` on a `frozenset`, `coverage`'s closing-edge charge,
  the reversal edge count — 4, verified exhaustively, not 2 — and a brute-force
  path enumerator that omitted length-1 paths and double-counted directions).
  **Cross-check (Lead):** on both census cells the module reproduces the Lead's
  independent frozen-edge set **exactly** — eil101 89 edges, m = 12, frozen
  fraction 0.8617; u1k 1000 edges, m = 1, 0.9985; symmetric difference 0 in both.
  The census numbers below are still the Lead's (produced before the fix); the
  module is now the instrument that should regenerate them.
* The interesting untested cell is a *multimodal* landscape at a moderate budget
  (n ≈ 5000, B ≈ 2 s), where an ensemble is diverse **and** cheap enough that
  K = 5 seeds is affordable. The host's memory did not allow it this round.
* `min_frac < 1.0` (quorum consensus) is untested; it freezes more edges but the
  frozen edges are then not common to all members, which weakens Corollary A.

## Route A3 measured rows (append)

`tsp/routes/r7_a3/consensus.py --selftest` now **passes: 0 failures** (was: did not finish; the hang was
an isolated-vertex loop in `_chains`, plus 6 real defects fixed — endpoint-vs-interior walk semantics,
cycle closure on unanimous tours, `frozenset.intersection` on a frozenset, coverage's closing-edge
accounting, the reversal edge count (4 occurrences, not 2 — measured exhaustively, not assumed), and two
brute-force enumerator omissions). Command:
`OMP_NUM_THREADS=1 taskset -c 4 .venv/bin/python -m tsp.routes.r7_a3.consensus --selftest` → `a3 consensus selftest: 0 failure(s)`.
No `E7-A3-001`-scale cell was run by this route after the stop order (the Lead's census numbers in this
report are unaffected). Units checked by the selftest against independent references: identical tours ⇒
one whole-V fragment and coverage 1.0; 3 pairwise edge-disjoint 8-cycles ⇒ empty consensus and all
singletons at 0.6/0.8/1.0; consensus == brute-force support filter over all edge portraits (7 v, 5 tours);
`consensus_paths` == maximal simple paths (itertools); partition validity via `tourlib.check_system`;
contiguous cuts satisfy `internal + m boundary edges == c(tour)` with `c` from the harness;
planted reversal localises to its region in **20/20 draws**; `unfreeze` preserves arrangement cost exactly
under `headtail` and `budget` policies and excludes the source tour for a wrong (different-tour) compressions.
Unverified: every number in the census above was produced by the Lead, not by this module.
