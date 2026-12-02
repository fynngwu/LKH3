# C-MG2-002 — A binary degree-two LP optimum need not be a tour (refuted)

- **Type:** Conjecture (historical)
- **Route:** M-G
- **Owner:** math-open; Round 3 correction by agent-12
- **Date:** 2026-12-02
- **Status:** refuted
- **Strength:** proof-sketch
- **Provenance:** [REDISCOVERED] simple degree-two counterexample; no novelty claim.
- **Review:** unreviewed
- **Dependencies:** [T-MG2-002](../theorems/T-MG2-002-degree-two-models-and-duals.md) (replacement); [X-MG2-001](../counterexamples/X-MG2-001-degree-two-separation-witnesses.md) (`bridged_triangles6`).

## Statement

The historical conjecture said that if the degree-two LP has an optimal point in `{0,1}^E`, its value equals TSP. False for both the uncapped and the capped LP, even if the optimal binary point is unique among capped optima. A binary degree-two point is a simple 2-factor, not necessarily connected. In the uncapped LP, an integer point may also have doubled edges and need not even be a simple 2-factor.

## Assumptions

Undirected complete graph, finite symmetric costs. The refutation is an integer metric at `n=6`. For `3≤n≤5`, every binary 2-factor is a tour, and the **capped** value equals TSP; the uncapped gap can still be strict at `n=4`.

## Motivation

An exact relaxation value needs a tour on the optimum face, not merely integrality of a returned point. A fractional optimum point can also coexist with optimal tours.

## Derivation

`bridged_triangles6`: costs 1 on two disjoint triangles and their single bridge, 2 elsewhere. Any degree-two point has total mass 6 and costs at least 6. The two triangles attain 6 as a binary point of both LPs. Any tour must cross between the triples twice or more; only one cheap crossing edge exists, so its cost is at least 7, attained by `(0,3,4,5,2,1)`. No solution of cost 6 is a tour. The original equivalences are replaced in [T-MG2-002](../theorems/T-MG2-002-degree-two-models-and-duals.md).

## Evidence

[X-MG2-001](../counterexamples/X-MG2-001-degree-two-separation-witnesses.md) and its [exact output](../../tsp/routes/mg_open/data/round3-exact-faces.json) certify `(U,C,I,S,T)=(6,6,6,7,7)`, with one optimal binary 2-factor and four optimal tours. Legacy [conj.json](../../tsp/routes/mg_open/data/conj.json) is historical only; it reports uncapped returned points and does not measure the capped subtour gap.

## Counterexamples

The bridge witness refutes the binary implication directly. `uniform4` refutes “fractional optimum point ⇒ positive gap”, since fractional optima can be mixtures even when all LP values equal TSP. `prism6` shows genuine fractionality loss `C=S<I`, independently of any legacy run.

## Status

Refuted (Round 3, 2026-12-02); exact refutation pending V review.

## Dependencies

T-MG2-002, distinct feasible sets; X-MG2-001, exact separation witnesses.

## Implications

Connectivity cuts can close some, but not all, gaps; `petersen10` still has `S<T`. [T-MG2-003](../theorems/T-MG2-003-optimal-face-recovery.md) recovers capped or SEC fixings without conflating the LP and TSP optimum faces.

## Open Questions

Next independently check the first-size examples and the capped vertex description in [T-MG2-002](../theorems/T-MG2-002-degree-two-models-and-duals.md). Do not infer an incidence rate for capped fractional optima from the old uncapped experiment.

## Review Notes

Unreviewed.

## Correction history

- **2026-12-02 (Round 3).** Old text called the doubled matching “the integral 2-factor M ∪ M” and also defined “integral” as `x∈{0,1}^E`. The witness with `x_e=2` did **not** refute the stated binary premise; use the exact six-vertex binary witness instead.
- “The LP optimum was integral in 700/700 instances, and equal to OPT in only 14/700 (2 %)” is withdrawn as evidence for either the binary premise or the claimed gap attribution. [The instrument](../../tsp/routes/mg_open/exp2_boundtax.py) calls the uncapped routine and tallies its returned point. Its labelled `frac_lp_eq_opt` uses `(nz == n) and (abs(L-hk)<1e-6)` (not a standalone value test); the [displayed cells](../../tsp/routes/mg_open/data/conj.json) of that predicate add to **7/700**, not 14/700. `nz==n` is not a connectivity check. These are code/artifact readings, not a rerun or a corrected estimate of LP equality frequency.
- “the deficit is the *subtour* (integrality) gap, not the fractional-vertex gap” did not separate capacities, fractionality, and connectivity. All three separate in exact metrics.
- **Replacement:** [T-MG2-002](../theorems/T-MG2-002-degree-two-models-and-duals.md) and [X-MG2-001](../counterexamples/X-MG2-001-degree-two-separation-witnesses.md).
