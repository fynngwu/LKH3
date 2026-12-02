# X-MD-001 — Finite counterexamples to ordering and monotonicity in the archived suite

- **Type:** Counterexample
- **Route:** M-D
- **Owner:** route-md
- **Date:** 2026-12-02 (Round 3 correction)
- **Status:** refuted (only the finite ordering and monotonicity predictions below)
- **Strength:** numerical
- **Provenance:** [ORIGINAL] finite archived suite findings; no asymptotic inference.
- **Review:** unreviewed
- **Dependencies:** [E-MD-001](../empirical-findings/E-MD-001-exact-2opt-landscape-statistics.md), [E-MD-003](../empirical-findings/E-MD-003-round3-cached-reconciliation.md), [D-MD-006](../definitions/D-MD-006-kick-conventions.md)

## Statement

The C-draft-1 prediction `K(9)>K(8)>K(7)` fails for the specified uniform seed means: `19/12 < 7/4` at `9` versus `8`. The concurrently predicted `optimal_basin_mass(9)<optimal_basin_mass(7)` actually holds in the archived uniform best means (`0.885933<0.947454`), but the entire sequence is not monotone. No asymptotic rate is determined. C-draft-2's monotone decline in own-basin return fails as a description of this suite and legacy proposal: the collinear means strictly increase from about `0.066667` to `0.128967`, and the conditional uniform means are not monotone decreasing.

## Assumptions

The finite seeds, full 2-opt, float and tolerance conventions of E-MD-001. Return means restricted to multi-attractor (`K>1`) instances are descriptive and have changing sample composition. “Kick” here means the connected-four-edge convention with no acceptance.

## Motivation

Keep the negative finite predictions and avoid treating them as refutations of limits or statements about standard ILS.

## Derivation

Read the fixed-size arithmetic means directly from E-MD-003. `Q(a,a)` is the exact local intersection probability under a specified kick law, not a proxy equal to total basin mass, and there is no `n`-independence claim.

## Evidence

[Archived descent](../../tsp/routes/md_dyn/data/descent_stats.csv), [transitions](../../tsp/routes/md_dyn/data/transition_stats.csv); [E-MD-003](../empirical-findings/E-MD-003-round3-cached-reconciliation.md) gives corrected conditional means, sample sizes and a read-only reproduction command.

## Counterexamples

The displayed diminishing `K` mean from 8 to 9 and the increasing legacy collinear return means are the finite counterexamples. They say nothing about eventual behaviour of uniform seeds or a population expectation. L-MD-003 separately addresses the exact collinear count and its geometry.

## Status

Finite predictions refuted, 2026-12-02. Whether an asymptotic law holds for a specified distribution is open.

## Dependencies

E-MD-001/003 for the finite data; D-MD-006 for naming the support, [D-MD-007](../definitions/D-MD-007-perturbation-destination-law.md) for interpreting return.

## Implications

Do not transfer a small finite departure from monotonicity to a theorem about exponential growth or annealing outcomes.

## Open Questions

If a population trend is revisited, prespecify the distribution, target estimand and finite-size prediction, with proper matched controls at each strength; do not extend this archive by default.

## Correction history

- 2026-12-02 Round 3: retract “'at least exponential' ... is decisively false” as an asymptotic statement; [E-MD-003](../empirical-findings/E-MD-003-round3-cached-reconciliation.md) supports only the finite order failure. Replace “the required `(9) < (7)` is also not established” with the actual archived means and use its corrected `K>1` fractions (at `n=7` no clustered row qualifies). The old explanation “governed by ... basin width, not by `n`” is not an implication of support-cardinality invariance; see [D-MD-007](../definitions/D-MD-007-perturbation-destination-law.md).

## Review Notes

Awaiting V.
