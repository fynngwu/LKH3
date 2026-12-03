# A7 REPORT — Round 5: zero-gain graphs, minimax barriers, and the migration experiment

Route A7 (Q5: *does topological migration among near-equal-cost tours, which keeps
the good structure, create search exits that a random kick does not?*).
Owner `a7`, 2026-12-03.  Code: `tsp/routes/r5_a7/`.

## Headline

**No — zero-gain structural change is a *worse* exit than a random kick at
matched move count, and the mechanism is that a gain-0 exit cannot raise cost,
so it stays inside the starting optimum's level set while the descent that
follows it is cost-non-increasing.**  At γ = 1, P(return to the same optimum) is
**0.553** for the zero-gain exit vs **0.124** for the double-bridge kick, a paired
gap of 1329 vs 128 seeds.  There is no `ALG5-A7-001`: the hypothesis failed.

The measured reason it can fail *before* any experiment is run: two optimal
tours of `symmetric n=9 seed 0` are equal-cost, 3 edges apart, and separated by
a **barrier of exactly 8** over 2-opt — while a single Or-opt move joins them at
zero gain (T5-A7-001, X5-A7-001).

## Deliverables

| record | file | content |
|---|---|---|
| E5-A7-001 | `research/empirical-findings/E5-A7-001-zero-gain-graph-census.md` | zero-gain component census, n=5..9, three families × {2-opt}, {2-opt,Or-opt}, {Or-opt}, plus 3-opt |
| E5-A7-002 | `research/empirical-findings/E5-A7-002-matched-move-count-migration.md` | the controlled migration table, 200 seeds/cell, 5 operators, γ=1,2,3 |
| E5-A7-003 | `research/empirical-findings/E5-A7-003-single-local-optimum-cost-level.md` | every local optimum sits on one cost level ⇒ "better optimum" is unreachable by construction |
| T5-A7-001 | `research/theorems/T5-A7-001-exact-minimax-barriers-between-optima.md` | exact β per family and per move family |
| X5-A7-001 | `research/counterexamples/X5-A7-001-equal-cost-not-zero-gain-connected.md` | witness: equal cost, 3 edges apart, **not** zero-gain connected under 2-opt |
| code | `tsp/routes/r5_a7/{instances,zero_gain,barrier,descent,kicks,migration,census,selftest}.py` | selftest: `PYTHONPATH=. .venv/bin/python -m tsp.routes.r5_a7.selftest` → **PASSED** |

No `ALG5-A7-001` is minted: BRIEF item 4 says to mint it only if (3) shows a
real effect, and it does not.

## 1. The zero-gain graph: equal cost does not imply connectivity

Built from the **moves** (exact integer gain == 0), never from the costs, and
cross-checked against an independent cost-based construction.

Per family, n ∈ {5,6,7,8,9}, 3 seeds each, level `{c ≤ c*}`:

| family | opt-set size (mean) | usual 2-opt components | usual Or-opt components |
|---|---|---|---|
| symmetric | 1.00, 3.33, 3.00, 2.00, 2.67 | mostly 1; **`2/2` × 3 at n=9** | **`2/1` × 3 at n=9** |
| clustered | 1.00 at every n | `1/1` | `1/1` |
| generic | 1.00 at every n | `1/1` | `1/1` |

Reading `sum-of-sizes/#components`: at n=9 the symmetric family has three
instances whose two optimal tours are **two isolated 2-opt components** and a
**single Or-opt component**.  Adding 3-opt changes nothing on any of the 45
cells.  So the BRIEF's "(a) 2-opt alone vs (b) 2-opt+3-opt" question answers as
**Or-opt, not 3-opt**, and the answer is "the family decides whether the plateau
is connected at all".

## 2. Barriers

Exact minimax, all tours, increasing-threshold union-find with path
reconstruction.  The single non-trivial row:

    symmetric n=9 seed 0:  a=[0,1,3,8,6,5,2,7,4], b=[0,1,6,3,8,5,2,7,4], both 40238
        β_{2-opt} = 8     path 40238 → 40246 → 40238
        β_{Or-opt} = 0    path 40238 → 40238   (one move)
        β_{2-opt,Or-opt} = 0

Every other instance with ≥2 optima has β = 0 in all three families; every
single-optimum instance has no pair to report (`n/a`, not 0).

## 3. The migration experiment

200 seeds per cell, five operators, paired seeds, identical 60-move
best-improvement descent (2-opt + Or-opt, non-increasing, simple path — no tour
revisited and no move accepted whose edge set is unchanged, because
`local.or_opt` can return its own input at gain 0; measured 21 of 22 gain-0
Or-opt descriptors at `symmetric n=9 seed 0`).

Aggregate over the 7 non-degenerate groups (mean P(same)):

| γ | double_bridge | zero_gain | cheapest | backbone | controlled_walk |
|---|---|---|---|---|---|
| 1 | 0.124 | **0.553** | 0.219 | 0.092 | 0.552 |
| 2 | 0.210 | 0.328 | **0.071** | 0.176 | 0.329 |
| 3 | 0.258 | **0.552** | 0.154 | 0.238 | 0.549 |

Paired against the kick at γ=1: zero-gain loses 1329 seeds and wins 128.
`P(better) = P(worse) = 0.000` in **all 30 cells** (structural, §4 below).
`cheapest` is the only operator that beats the kick, and only at γ=2.

## 4. Why the "better optimum" column is empty

Every instance in the suite has local optima on **exactly one cost level**
(verified three ways: `all_local_optima`, `enumerate.descent_targets`, and
`start_is_opt=True` for all 129 experiment rows).  So migration can only swap
between equal-cost optima.  29 of 36 (family, n, seed, start) groups are fully
degenerate — P(same) = 1.000 for every operator — because the instance has a
unique local optimum; that is all 12 `generic` and all 12 `clustered` groups.

## 5. Mechanism (required by the BRIEF when the effect is null)

1. **Level-set preservation.** A gain-0 move keeps `c(T') = c(S)`. The following
   descent is cost-non-increasing, so from `T'` it can only visit tours of cost
   ≤ c(S) and must land on an optimum of that same level. The kick raises cost
   (measured +291 … +25 642 depending on γ), which is exactly the licence the
   descent needs to leave the basin. Zero-gain structure preservation preserves
   *precisely the invariant that must be broken*.
2. **It is often literally a no-op.** On `generic` and `clustered` there are
   **zero** non-trivial zero-gain moves at any local optimum at n = 7,8,9 (all
   distances distinct integers, no zero-gain 4-cycle). There the "zero-gain exit"
   is the identity operator.
3. **Instrument caveat that turned into evidence.** 21 of the 22 gain-0 Or-opt
   descriptors at `symmetric n=9 seed 0` are *self-loops* (same edge set); they
   had to be filtered out of the kickers before the table was interpretable.
4. `controlled_walk` ≡ `zero_gain` in outcome (0.552 vs 0.553): controlling the
   walk adds nothing once the walk is restricted to gain-0 moves.

## 6. Instrument defects found and fixed this block

Recorded because they would invalidate a successor's numbers:

- **Barrier sweep (2 defects, caught by an independent DFS cross-check, not by
  internal consistency):** (a) activating and unioning tour-by-tour misses edges
  between two tours that are both new at the same level; (b) the endpoint on the
  *lower* cost level is never activated because the sweep starts at
  `max(c(a), c(b))`.  Both fixed; the tool now agrees with brute-force DFS in
  `selftest.py` check [4].
- **`local.or_opt` degeneracy:** `or_opt(T, 2, 1, 0, False)` returns `T` itself
  for these tours, with gain 0.  Every descent and every kick now drops moves
  that do not change the edge set; without that, a budgeted descent re-selects
  the same self-loop forever.
- **Instance families were redesigned.** The naive families (uniform, Gaussian
  clumps, reflection layout) gave a single local optimum on 20/20, 18/20 and
  14/15 sampled instances and would have made the whole experiment vacuous. The
  shipped `symmetric` family is built from coincident clusters closed under an
  exact integer reflection, which *guarantees* multiplicity; see
  `instances.py`.

## 7. Scope and honesty

- n ≤ 9, exact integer matrices, **complete** tour enumeration — no sampling.
- Three declared families; results are reported per family and never pooled.
- No timing claims anywhere; everything is combinatorial.
- Status of every record: `numerically-supported`, `review: unreviewed`.
  A successor or `AUD-V-5-*` must not promote these to proved.
- The mechanism in §5 is a derivation, not a proof: it explains *why* a
  gain-0 exit cannot leave a cost level, but the finite table is the evidence.

## Reproducing

```
PYTHONPATH=. .venv/bin/python -m tsp.routes.r5_a7.selftest
PYTHONPATH=. .venv/bin/python -m tsp.routes.r5_a7.census    --n 5,6,7,8,9 --seeds 3 --jobs 1
PYTHONPATH=. .venv/bin/python -m tsp.routes.r5_a7.migration --seeds 200 --gammas 1,2,3 \
        --sizes 6,7,8,9 --inst-seeds 3
```

`census.py` and `migration.py` print markdown tables on stdout; raw JSON rows go
to the same stream prefixed `JSON ` and are not committed (data policy §1b).
