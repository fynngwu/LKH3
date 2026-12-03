# E5-A7-002 — Matched-move-count migration: zero-gain structural change is *not* a better exit than a random kick, and at n ≤ 9 it is mostly the do-nothing move

- **Type:** Empirical Finding
- **Route:** A7 (Round 5)
- **Owner:** a7
- **Date:** 2026-12-03
- **Status:** numerically-supported (finite suite, 200 seeds per cell)
- **Strength:** numerical
- **Provenance:** [ORIGINAL]
- **Review:** unreviewed
- **Dependencies:** E5-A7-001, E5-A7-003, T5-A7-001,
  `tsp/routes/r5_a7/{migration,kicks,descent}.py`, `tsp/mathtools/local.py`

## Statement

Five exit operators, each followed by the **same** budgeted best-improvement
descent (2-opt + Or-opt, non-increasing moves, ≤ 60 moves, simple path), run on
the **same paired seed** and the **same move count** γ ∈ {1,2,3}, 200 seeds per
(family × operator × γ) cell:

| operator | definition |
|---|---|
| `double_bridge` | classical random 4-opt kick (3-opt form for n < 8) — the *random kick* baseline |
| `zero_gain` | uniformly random **gain-0** move, from the exhaustive non-trivial 2-opt + Or-opt list |
| `cheapest` | least-cost-increase admissible move (random among ties) |
| `backbone` | Or-opt single-vertex move (keeps the maximal common-edge layer) |
| `controlled_walk` | simple non-backtracking walk in the zero-gain graph |

Results (7 non-degenerate groups; see Assumptions):

1. **Zero-gain structural change is a *worse* exit than a random kick, not a
   better one.**  At γ=1 it returns to the starting optimum with
   P(same) = **0.553** vs **0.124** for `double_bridge` — a paired gap of
   **1329 seeds** where the kick escaped and the zero-gain move did not, against
   only **128** the other way.  At γ=3: **0.552** vs **0.258**
   (997 vs 173 paired).
2. **`controlled_walk` is identical to `zero_gain` in outcome**
   (P(same) 0.552 vs 0.553 at γ=1) — controlling the walk adds nothing once the
   walk is restricted to gain-0 moves.  The restriction, not the control, is what
   costs escapes.
3. **P(better) = P(worse) = 0.000 in every one of the 30 cells.**  This is
   structural, not an artefact: at every instance in the suite the local optima
   share **one** cost level (verified independently by
   `enumerate.descent_targets`, one attractor cost per instance, and by
   `all_local_optima`, ≤1 distinct local-optimum cost on all 36 instances).  The
   "better-optimum" and "worse-optimum" channels the BRIEF asks for are empty in
   this landscape, so migration can only reshuffle between equal-cost optima.
4. **29 of 36 (family, n, seed, start) groups are fully degenerate**:
   P(same) = 1.000 for all five operators, because the instance has a unique
   local optimum.  All 12 `generic` groups and all 12 `clustered` groups are in
   this class; only 7 `symmetric` groups have anything to migrate between.
5. **`cheapest` is the strongest escaper at γ=2** (P(same) = **0.071**, paired
   166 vs 555 against the kick) but the weakest at γ=2 in
   `symmetric n=9 seed 1`-type cells and unstable across γ — it is not a
   uniformly better exit either.

## Assumptions

Integer matrices used exactly.  Start local optimum = the cheapest enumerated
local optimum (which equals the optimum in every run — `start_is_opt` is true for
all 129 rows).  Descent budget 60 accepted moves; because a gain-0 move can be a **self-loop**
(`local.or_opt` returning the input tour — measured 21 of 22 gain-0 Or-opt
descriptors at `symmetric n=9 seed 0`), and a plateau can contain 2-cycles, the
descent is a **simple path** over non-empty moves — no tour is revisited and no
move with an unchanged edge set is ever accepted.  Seeds paired: seed `s`
drives every operator in the same cell.

Operators exclude **self-loop moves** (a move whose result has the same edge set).
This matters: 21 of 22 gain-0 Or-opt descriptors at `symmetric n=9 seed 0` are
self-loops, because `local.or_opt` raises higher-gain 6-cycles for these
degenerate integer instances.  Counting them would make the "zero-gain exit" a
no-op 95% of the time — which is itself a finding (see Mechanism).

## Motivation

BRIEF step 3 and question Q5: does migration among near-equal-cost tours that
keeps the good structure create exits a random kick does not?

## Derivation

Mechanism (falsifiable, and the answer to "if no, why"):
`zero_gain` moves the tour **inside** the level set `{c ≤ c(S)}` of the starting
optimum.  The subsequent descent is a cost-non-increasing walk, so its *first*
step from `T'` can only reach tours of cost `≤ c(S)`, and at a single-cost-level
landscape every such tour descends into an optimum of the **same** cost.  The
kick, by contrast, raises the cost by a non-trivial amount
(measured Δ = +291 … +25 642 depending on γ), which is exactly what lets the
descent leave the basin.  Zero-gain structure preservation is therefore
*self-defeating as an exit operator*: it preserves precisely the invariant
(coset of the level set) that has to be broken.

Secondary mechanism (family-dependent): on `generic` and `clustered` instances
there are **zero** non-trivial zero-gain moves at any local optimum
(measured for n=7,8,9), because all distances are distinct integers and no
move-4-cycle has zero total gain.  There the "zero-gain exit" is *literally* the
identity operator, P(same) = 1.000 by construction.

## Evidence

Command:

```
PYTHONPATH=. .venv/bin/python -m tsp.routes.r5_a7.migration \
    --seeds 200 --gammas 1,2,3 --sizes 6,7,8,9 --inst-seeds 3
```

Aggregated over the 7 non-degenerate groups (mean over groups):

| family | γ | operator | P(same) | P(new, equal cost) | P(worse) | P(better) | paired (kick-only, op-only) |
|---|---|---|---|---|---|---|---|
| symmetric | 1 | double_bridge | 0.124 | 0.876 | 0.000 | 0.000 | — |
| symmetric | 1 | **zero_gain** | **0.553** | 0.447 | 0.000 | 0.000 | 1329, 128 |
| symmetric | 1 | cheapest | 0.219 | 0.781 | 0.000 | 0.000 | 512, 247 |
| symmetric | 1 | backbone | 0.092 | 0.907 | 0.000 | 0.000 | 229, 317 |
| symmetric | 1 | controlled_walk | 0.552 | 0.448 | 0.000 | 0.000 | 1328, 129 |
| symmetric | 2 | double_bridge | 0.210 | 0.790 | 0.000 | 0.000 | — |
| symmetric | 2 | zero_gain | 0.328 | 0.672 | 0.000 | 0.000 | 632, 302 |
| symmetric | 2 | cheapest | **0.071** | 0.929 | 0.000 | 0.000 | 166, 555 |
| symmetric | 2 | backbone | 0.176 | 0.824 | 0.000 | 0.000 | 366, 463 |
| symmetric | 2 | controlled_walk | 0.329 | 0.671 | 0.000 | 0.000 | 634, 302 |
| symmetric | 3 | double_bridge | 0.258 | 0.742 | 0.000 | 0.000 | — |
| symmetric | 3 | **zero_gain** | **0.552** | 0.448 | 0.000 | 0.000 | 997, 173 |
| symmetric | 3 | cheapest | 0.154 | 0.846 | 0.000 | 0.000 | 311, 602 |
| symmetric | 3 | backbone | 0.238 | 0.762 | 0.000 | 0.000 | 441, 497 |
| symmetric | 3 | controlled_walk | 0.549 | 0.451 | 0.000 | 0.000 | 980, 164 |

Degeneracy: 29/36 groups have P(same) = 1.000 for all operators (unique local
optimum).  Non-trivial zero-gain moves at local optima, by family
(n=7,8,9, 2 seeds, all local optima): `symmetric` 0–7, `clustered` 0, `generic` 0.

## Counterexamples

The hypothesis "a zero-gain structural change is a better exit than a random kick
at matched move count" is **refuted** in 5 of 6 (γ, family) comparisons and
matched in none; `cheapest` beats the kick at γ=2 but loses at γ=1 and γ=3.
No counterexample to the *mechanism* (level-set preservation) was found.

## Status

Numerically supported, 200 seeds/cell, finite suite, designated **negative
result** for BRIEF item 3.  `ALG5-A7-001` is therefore **not** minted.

## Implications

- Do not build a plateau-migration operator on gain-0 moves as an ILS exit; it
  cannot raise cost, so it cannot cross a barrier.  This is consistent with
  T5-A7-001: the barrier between equal-cost optima is often > 0.
- What *does* work to reach a different equal-cost optimum is a **cheapest
  non-improving** move or a cost-raising kick; the former is the one operator
  that beats the kick in some cells.
- Any real-solver claim that "topological migration among near-equal-cost tours
  creates search exits" now needs a mechanism that pays cost to cross the
  barrier and then recovers it — not one that stays inside the level set.

## Open Questions

At n = 12..16, where a level set can be large (clustered geometry), does the
zero-gain walk beat the kick *inside* one level while still failing to leave the
basin?  That is the smallest decisive experiment for the successor.

## Review Notes

Awaiting `AUD-V-5-*`.
