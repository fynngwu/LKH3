# C-MG2-001b — Once-tight full audit field (three-way equivalence refuted)

- **Type:** Conjecture (historical)
- **Route:** M-G
- **Owner:** math-open; Round 3 correction by agent-12
- **Date:** 2026-12-02
- **Status:** refuted
- **Strength:** proof-sketch
- **Provenance:** [REDISCOVERED] the surviving direction is elementary LP duality and a value comparison; no novelty claim.
- **Review:** unreviewed
- **Dependencies:** [T-MG2-002](../theorems/T-MG2-002-degree-two-models-and-duals.md) (replacement); [X-MG2-001](../counterexamples/X-MG2-001-degree-two-separation-witnesses.md) (`matching4`).

## Statement

With `r_e=c_e−y_i−y_j` and `B(y)=2Σy+Σ_e min(r_e,0)`, the inherited conjecture asserted that under `B(y)=TSP`, the following are equivalent: `(T)` `y` is an optimal degree-two LP price vector, `(F)` `r≥0`, and `(C)` the attaining tours are exactly all optimal tours. The LP as written in the inherited theorem was uncapped. This equivalence is false for that model and still false if `(T)` is read as the capped model.

## Assumptions

Finite real symmetric costs on `K_n`, `n≥3`, with `B` as above, no uniqueness assumption. “Full field” was shorthand for `r≥0`, not for the full capped dual (which has upper-bound prices as well).

## Motivation

Separate whether a bound is attained by tours, whether the prices are feasible for the uncapped dual, and whether the prices are optimal for the capped dual.

## Derivation

Under `B(y)=TSP`, `(C)` holds by equality of values, and `y` is necessarily capped-dual optimal because `B(y)≤C≤TSP`. In that domain, `(F)` is equivalent to uncapped-dual optimality: `r≥0` supplies uncapped feasibility and uncapped objective `2Σy=B(y)=TSP`; feasibility is necessary in reverse. Neither of those uncapped properties follows from `(C)`. Outside the tight domain, uncapped-optimal prices may certify no tours, and mere feasibility `r≥0` does not even imply uncapped optimality. In any model, no attained bound can select just a subset of tied optimal tours if attainment is defined by equality of costs. The exact product conditions are given in [T-MG2-002](../theorems/T-MG2-002-degree-two-models-and-duals.md).

## Evidence

`matching4`: `c_01=c_23=1`, all other costs 2, prices `y_v=1`. Residuals are −1 on the two cheap edges, 0 otherwise. `B=6=TSP` and both optimum tours are certified, while the uncapped value is 4. See [X-MG2-001](../counterexamples/X-MG2-001-degree-two-separation-witnesses.md) for the exact proof, code, and results.

## Counterexamples

The tight `matching4` field refutes `(C)⇒(F)` and `(C)⇒(T)` when `(T)` is the uncapped reading; for the capped reading it refutes `(T)⇒(F)`. An uncapped-optimal but nontight field exists on the same instance (`y_v=1/2`). No nonoptimal tour can ever attain `B(y)=TSP` on any instance.

## Status

Refuted (Round 3, 2026-12-02) as a three-way equivalence. The correct conditions and ties statement are in [T-MG2-002](../theorems/T-MG2-002-degree-two-models-and-duals.md), pending independent V review.

## Dependencies

T-MG2-002, projected capped dual and the uncapped feasibility condition; X-MG2-001, explicit counterexample.

## Implications

A tight non-full field is routine when the box bounds matter. Its negative residuals are mandatory at the attained value, not evidence of failure. An LP body at the bound does not itself yield a tour.

## Open Questions

Review this replacement with V; test whether extracting exact signs from a numerical capped solver recovers the independently computed `matching4` fixings, with both tied tours retained.

## Review Notes

Unreviewed.

## Correction history

- **2026-12-02 (Round 3).** “The following three are equivalent for every tight field y” is false. It conflated capped and uncapped dual feasibility. This file retains its canonical ID `C-MG2-001b`; the old in-file heading `C-MG-001` was a namespace typo, not a distinct ID here.
- The old evidence alleged “instances where a non-optimal tour achieves LB with a *non-LP* field” and cited `X-MG-002`. Withdrawn: the given definition `LB=TSP` makes this impossible algebraically. No matching counterexample record was found at the base. Tight doesn't mean a particular solver returned that `y`, but it **does** mean capped-dual optimality.
- The old derivation's “x_e = 1 ⇒ r_e = 0 and x_e = 0 ⇒ r_e ≤ 0” interchanged models/signs. Uncapped allows no negative residual; for the capped Lagrangian the negative edges have `x_e=1`. The claim that a dual field can “‘certif[y]’ only that one” of several tied optimal tours is also withdrawn: a selected primal support is not the entire optimal face.
- **Replacement:** [T-MG2-002](../theorems/T-MG2-002-degree-two-models-and-duals.md). [C-MG2-001](C-MG2-001-certification-by-tight-audit-field.md) retains only the definitional certification result.
