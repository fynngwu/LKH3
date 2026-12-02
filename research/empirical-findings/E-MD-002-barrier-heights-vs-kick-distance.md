# E-MD-002 — Archived barrier heights and directed kick-distance summaries

- **Type:** Empirical Finding
- **Route:** M-D
- **Owner:** route-md
- **Date:** 2026-12-02 (Round 3 correction)
- **Status:** numerically-supported (archived summaries under corrected conventions only)
- **Strength:** numerical
- **Provenance:** [ORIGINAL] Round 2 measurement prompted by EXT1-05; Round 3 correction from source and archived summaries.
- **Review:** unreviewed
- **Dependencies:** [D-MD-005](../definitions/D-MD-005-barrier-height.md), [D-MD-006](../definitions/D-MD-006-kick-conventions.md), [E-MD-001](E-MD-001-exact-2opt-landscape-statistics.md), [E-MD-003](E-MD-003-round3-cached-reconciliation.md)

## Statement

The endpoint-normalised 2-opt minimax `β` and directed kick rounds are distinct. On 60 multi-attractor instances in the archive, the mean raw cached `β_max` by `n=6,…,10` is about `0.015170, 0.021015, 0.038376, 0.033950, 0.032933`. The per-instance 3% range cap is false. On the retained **upper triangle of directed** kick distances (all finite in the archive), 17,004/21,688 are direct; 10/60 instances vary in distance. One Spearman value is defined (`0.0717219` at `uniform_n10_s19`), which does not establish absence of signal. This is for the legacy connected-four-edge proposal after best 2-opt, not the standard double bridge. Collinear `β=0` is explained by neutral paths, not equal costs alone.

## Assumptions

Canonical undirected tour graph, best-improvement on archived float costs, `TIE_EPS=1e-12`. Minimax walks use 2-opt edges; proposals are jumps of a different kind. For the kick distance the upper triangle picks an ordering-dependent orientation; no implication about all ordered pairs or strong connectivity.

## Motivation

Preserve the measured object while correcting the count and the conclusion about interpretation (EXT1-05).

## Derivation

[Historical engine](../../tsp/routes/md_dyn/descent.py#L868-L921) performs **directed** BFS on positive counts and slices its upper triangle before ranking; correlation is undefined when either variable is constant, fewer than three pairs qualify, etc. `β` is the symmetric endpoint-normalised 2-opt minimax; [L-MD-002](../lemmas/L-MD-002-minimax-and-activation-barriers.md) proves its equivalence to the historical basin-to-root formulation and why `φ_out=β_max` for a cheapest root in the complete comparison. See [E-MD-003](E-MD-003-round3-cached-reconciliation.md) for the independent threshold check and reaggregation.

## Evidence

[Barrier CSV](../../tsp/routes/md_dyn/data/barrier_stats.csv), [transition CSV](../../tsp/routes/md_dyn/data/transition_stats.csv). Recombine and check one instance with [Round 3 verifier](../../tsp/routes/md_dyn/round3_checks.py) modes `cached` and `barrier`; see exact commands in E-MD-003. Full sweep and old selftest timing not rerun.

## Counterexamples

`uniform_n7_s18` has `β/(max c−min c)≈4.753394%` by endpoint threshold BFS. `uniform_n10_s19` has at least one selected distance two despite being planar/non-collinear. Equal-cost attractors alone do not imply zero `β` (L-MD-002); the line proof is in [L-MD-003](../lemmas/L-MD-003-geometric-controls-for-attractor-count.md).

## Status

Numerically supported as finite archived results, with corrections (2026-12-02). No statistical or asymptotic claim about predictive independence.

## Dependencies

D-MD-005/L-MD-002 for minimax, D-MD-006 for proposal, E-MD-003 for cached reinterpretation.

## Implications

Neither kick distance nor endpoint energy is a substitute for a stated stochastic kernel. Count both directions and mark unreachable pairs separately in a future directed study. Do not use a formal identity `φ_out=β_max` as evidence that an optimal basin is well or weakly protected.

## Open Questions

On one preselected small instance with variable `β`, certify reachability and directed-distance counts for each declared perturbation, then consider within-instance predictive comparisons with proper controls.

## Correction history

- 2026-12-02 Round 3: withdraw “32 916 of 43 376 ordered pairs (75.9 %)” and “in the other 59 there is no variation in `d_kick`” and “kick-graph distance carries **no** information”. Replace with the indexing, denominator, and diagnostic limit in [E-MD-003](E-MD-003-round3-cached-reconciliation.md). The directed BFS is not “a BFS on the symmetrised transition counts”.
- Withdraw “≤ 3 % of the total cost range in every case” ([E-MD-003](E-MD-003-round3-cached-reconciliation.md)) and “a basin contains tours cheaper than *both* attractors” as explanation for negative barriers ([L-MD-002](../lemmas/L-MD-002-minimax-and-activation-barriers.md)). Symmetric `β` does not have the asserted “asymmetric part”; directed activation is a separately defined quantity.
- The archived “double-bridge” label is superseded by [D-MD-006](../definitions/D-MD-006-kick-conventions.md); older stats are not rerun under a new convention.

## Review Notes

Awaiting V.
