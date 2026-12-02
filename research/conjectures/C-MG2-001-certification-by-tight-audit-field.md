# C-MG2-001 — A tight audit field certifies exactly the TSP optima (definitional)

- **Type:** Conjecture (historical ID; core statement is not open)
- **Route:** M-G
- **Owner:** math-open; Round 3 correction by agent-12
- **Date:** 2026-12-02
- **Status:** proof-attempt
- **Strength:** proof-sketch
- **Provenance:** [REDISCOVERED] immediate equality-of-values argument and classical LP weak duality; no novelty claim.
- **Review:** unreviewed
- **Dependencies:** [T-MG2-002](../theorems/T-MG2-002-degree-two-models-and-duals.md) for the model, bound, and exact attainment conditions.

## Statement

Let `B(y)=2Σ_v y_v+Σ_e min(c_e−y_i−y_j,0)` for arbitrary real prices `y`. “Tight” means `B(y)=TSP`, and “certified” means that a tour's complete cost equals `B(y)`. For a tight field the certified set is exactly the whole optimal tour set. For a nontight field it is empty. Tightness also implies capped-dual optimality, although not uncapped-dual feasibility.

## Assumptions

Complete loopless undirected graph, `n≥3`, finite real symmetric costs; no integrality, metric, uniqueness, or LP-marginal assumption. A historical definition of “unique optimal tour cost” did not express uniqueness of a tour and is unnecessary either way.

## Motivation

What can be checked from a bound and a candidate tour, and which part still requires finding a tour or closing the bound? The certification identity alone does not supply either.

## Derivation

Tight gives `c(T)=B(y)` iff `c(T)=TSP`, just by substitution; there is at least one optimum since the tour set is finite nonempty. By [T-MG2-002](../theorems/T-MG2-002-degree-two-models-and-duals.md), `B(y)≤C≤TSP`, so strict inequality to `TSP` implies no attaining tour, and equality forces `B(y)=C`. The sign test is equivalent to the original cost equality by the capped gap identity: include all negative-residual edges and no positive-residual edges. Minimizing `Σ_{e∈T}r_e` over all tours is *exactly* TSP for every `y`, since the two objectives differ by the same constant `2Σy` for every tour; it does not imply a faster decoder.

## Evidence

No data are needed for the definitional implication. [X-MG2-001](../counterexamples/X-MG2-001-degree-two-separation-witnesses.md) supplies tied, exactly certified examples, a tight field with negative residuals, and examples where the best capped bound is nontight. Its [output](../../tsp/routes/mg_open/data/round3-exact-faces.json) independently counts every tour reaching the displayed bounds. The legacy tight-field sample rates are not used.

## Counterexamples

A nonoptimal certified tour with the stated tightness is impossible. A different conjecture, that every tight field is uncapped-dual feasible, is refuted by `matching4` in [X-MG2-001](../counterexamples/X-MG2-001-degree-two-separation-witnesses.md). For every tight field its capped-dual extension is optimal.

## Status

2026-12-02: proof-attempt / proof-sketch pending V for the corrected statement; the definitional proof is complete as written. The claimed open certification question and old search for nonoptimal certified tours are closed by the definitions, not by experimental absence of examples.

## Dependencies

The identity from tightness does not require LP duality. T-MG2-002 supplies the bound and test, and proves the capped-dual assertion.

## Implications

All tied tours are preserved by a valid attained bound. To get a certificate one needs a candidate tour and its exact equality to a known feasible bound, not an externally supplied optimum. Exact optimal-face recovery and its connectivity limitation: [T-MG2-003](../theorems/T-MG2-003-optimal-face-recovery.md).

## Open Questions

Do not resample fields looking for nonoptimal attainment at exact equality. Instead, have V independently check that exact cap and cut prices have the claimed attainment conditions, then test a solver's ability to produce exact face witnesses on the fixed metrics.

## Review Notes

Unreviewed.

## Correction history

- **2026-12-02 (Round 3).** “The content of C-MG-001 is the *generalisation* of (ii) to all tight y” misstated an identity as an open problem; tightness already *is* equality with `TSP`. The old in-file heading `C-MG-001` was a typo for this record's `C-MG2-001` ID. The unsupported sampling headers and predictions are withdrawn as evidence of a nontrivial conjecture.
- “r_e = 0 on the optimal support and r_e ≤ 0 off it” gave the wrong general condition. For any capped field the negative edges are required at equality; an omitted negative edge incurs a penalty. No particular primal LP support determines the tied tour set.
- The old claim that tight fields can have `B(y)=TSP` although “their y is not an LP solution” is model-dependent. Such prices need not be feasible uncapped, but necessarily extend to a capped-dual optimum. This is not a different mechanism for attaining `B`.
- **Replacement:** [T-MG2-002](../theorems/T-MG2-002-degree-two-models-and-duals.md) and the structural consequence [T-MG2-003](../theorems/T-MG2-003-optimal-face-recovery.md).
