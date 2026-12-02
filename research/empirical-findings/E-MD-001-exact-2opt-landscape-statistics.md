# E-MD-001 — Archived exhaustive 2-opt landscape census, n=6…10

- **Type:** Empirical Finding
- **Route:** M-D
- **Owner:** route-md
- **Date:** 2026-12-02 (Round 3 correction)
- **Status:** numerically-supported (finite archived suite only)
- **Strength:** numerical
- **Provenance:** [ORIGINAL] Round 2 sweep; corrected by read-only census in Round 3.
- **Review:** unreviewed
- **Dependencies:** [D-MD-001](../definitions/D-MD-001-tour-state-space-and-2opt-move-graph.md), [D-MD-002](../definitions/D-MD-002-descent-maps-basins.md), [D-MD-006](../definitions/D-MD-006-kick-conventions.md), [E-MD-003](E-MD-003-round3-cached-reconciliation.md)

## Statement

Round 2 enumerated all `(n−1)!/2` undirected tours at `n=6,…,10` for each of **150** Euclidean instances (five families) with best and first strict-threshold 2-opt, yielding **300** instance/operator cells. With finite floating costs and the stated engine conventions:

- F1. Uniform-only `K` histograms (`24` instances per `n`): `1:21,2:3`; `1:17,2:7`; `1:12,2:7,3:4,4:1`; `1:14,2:6,3:4`; `1:11,2:8,3:2,5:2,6:1`. No finite-horizon ordering here proves or refutes asymptotic growth.
- F2/F6. `K` agrees 150/150 and 300/300 cells report no disconnected basin. These are definition consequences (fixed-point predicate and forward invariance, [L-MD-001](../lemmas/L-MD-001-deterministic-descent-basins.md)), not empirical laws. CSV agreement on counts alone does not certify equality of sets.
- F3. Uniform **best** optimal-basin masses averaged by size are `0.967, 0.947, 0.835, 0.886, 0.838`; these are not per-instance minima or first-improvement means. [E-MD-003](E-MD-003-round3-cached-reconciliation.md) gives both sequences and minima.
- F4/F5. Circle and jitter-circle cases had `K=1`; collinear cases had `K=8,16,32,64,128` with all roots optimal under the recorded tolerance. The exact geometry extensions, restricted assumptions and positive-tolerance counterexample are in [L-MD-003](../lemmas/L-MD-003-geometric-controls-for-attractor-count.md).
- F7. The **symmetrised** connected-four-edge proposal support over best-improvement roots had one component 150/150 and diameter 0–2, not proof of directed connectivity or of a classical ILS property. See [D-MD-006](../definitions/D-MD-006-kick-conventions.md) and [E-MD-002](E-MD-002-barrier-heights-vs-kick-distance.md). The archived depth columns are **void**.

## Assumptions

Floating Euclidean lengths and `TIE_EPS=1e-12`, full neighbourhood and fixed order. Uniform uses `[0,1)^2`; the other families use their own generation and coordinate scales, not all contained in that square. “Exhaustive” refers to the state space per instance, not the instance distribution or exact real arithmetic.

## Motivation

The archived suite is a small-instance control for dynamics; retain its descriptive results with the correct denominator and conventions.

## Derivation

Use fixed-point root counts, root-basin membership and mass under a uniform starting tour. Seed means are descriptive. For kick returns use overlap with the proposal support ([D-MD-007](../definitions/D-MD-007-perturbation-destination-law.md)), not basin volume. The historical depth DP visited decreasing costs and did not propagate already-computed lower-cost depths; the depth result cannot be salvaged by aggregation.

## Evidence

[Descent CSV](../../tsp/routes/md_dyn/data/descent_stats.csv), [transition CSV](../../tsp/routes/md_dyn/data/transition_stats.csv), [archived summary](../../tsp/routes/md_dyn/data/SUMMARY.md), [coordinates](../../tsp/routes/md_dyn/data/instances.json), [sweep code](../../tsp/routes/md_dyn/descent.py#L42-L80). At each size: uniform seeds `0…23` with `default_rng(10000*n+s)`; one regular circle (angle offset `0.123456789`); one radial jitter circle (`default_rng(20000+n)`, `0.02` scale jitter); two line and two cluster cases (`30000*n+s`, `40000*n+s`). See the read-only rerun in E-MD-003; the full 20-minute command was **not** run in Round 3.

## Counterexamples

Uniform minima `31/72` (best) and `59/2520` (first) defeat reading the mean as a floor. Growth and return interpretations are narrowed in [X-MD-001](../counterexamples/X-MD-001-exponential-K-and-kick-decay-refuted.md).

## Status

Numerically supported for the finite cached suite, 2026-12-02; interpretation corrected by E-MD-003 and no asymptotic claim. Historical depth columns invalid.

## Dependencies

D-MD-001/002 fix the domain and maps; L-MD-001/003 separate elementary properties from empirical rows; D-MD-006 names the legacy kick support.

## Implications

Cache useful as a baseline, not a causal analysis. Compare selectors by dynamics and basin membership/mass, not fixed-point count. Audit the depth instrument separately before reusing its columns.

## Open Questions

Use independent tiny verification of the depth recurrence if depth is required. Evaluate actual named perturbation proposals on bounded new instances, not by reinterpreting the archive.

## Correction history

- 2026-12-02 Round 3: replace “exact for `n <= 10` on the stated 60 instance cells (n ≤ 9)” and the per-row reading of “the mass of the optimal basin never drops below 0.83” with [E-MD-003](E-MD-003-round3-cached-reconciliation.md); correct the denominator to 150/300 and the mean's operator. “`K` grows far more slowly than exponentially” is unsupported asymptotically; only the displayed finite ordering was tested (X-MD-001).
- Replace “A descent path from `S` to its attractor is *not* a path inside `Bas(a)`” with [L-MD-001](../lemmas/L-MD-001-deterministic-descent-basins.md). Replace “Convex position kills multi-basin structure entirely” with the exact-cost scope of [L-MD-003](../lemmas/L-MD-003-geometric-controls-for-attractor-count.md).
- Replace “The double-bridge attractor transition graph ... is **connected**” with weak connectivity for the connected-four-edge **proposal** ([D-MD-006](../definitions/D-MD-006-kick-conventions.md)). The “depths” listed as usable output are contradicted by the DP order noted in E-MD-003.

## Review Notes

Awaiting V.
