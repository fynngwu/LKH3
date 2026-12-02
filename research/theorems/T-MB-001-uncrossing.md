# T-MB-001 — Round 2 uncrossing record (superseded)

- **Type:** Theorem
- **Route:** M-B
- **Owner:** math-geom
- **Date:** 2026-12-02 (correction; original 2026-12-01)
- **Status:** refuted (the original combined statement)
- **Strength:** proof-sketch (historical; do not use the old derivation)
- **Provenance:** [REDISCOVERED] Classical proper uncrossing; original Round 2 text at base `eea38e6eabcbac2f37303d8b8da8bf82fc76e787`.
- **Review:** unreviewed
- **Dependencies:** Historical [D-MB-001](../definitions/D-MB-001-euclidean-tour-crossing-lens-lune.md), now also superseded. Use [D-MB-002](../definitions/D-MB-002-embedded-tours-and-admissible-two-opt.md).

## Statement

Retire the original combined theorem. The replacement for exact parts (a) and (b) is [T-MB-005](T-MB-005-exact-uncrossing-and-contacts.md); the witness of (c) is independently verified and strengthened in [X-MB-001](../counterexamples/X-MB-001-noncrossing-not-two-opt.md); the unfinished (d) is settled by the explicit [X-MB-002](../counterexamples/X-MB-002-rounded-unique-crossing.md) with the scope and sharp margins in [T-MB-006](T-MB-006-rounded-uncrossing-margins.md). None is yet formally reviewed by V.

## Assumptions

The replacement records distinguish exact lengths from nearest rounding and labels from positions. Their scope is a complete undirected graph with unconstrained reconnection that must form one Hamiltonian cycle.

## Motivation

Retain the ID and the valid classical conclusion without propagating the invalid antipodal, overlap, or two-reconnection arguments.

## Derivation

See [T-MB-005](T-MB-005-exact-uncrossing-and-contacts.md) for the two-path admissibility argument and triangle equality/strictness at an intersection. No successive tie-removal argument is needed: any proper crossing, antipodal or not, gives an immediate strict improvement for the admissible matching. With collinear overlap of positive length $L$, the legal gain can be $2L$ or zero, depending on cyclic order. A noncollinear T-junction of disjoint nonzero edges is strictly improvable, even with distinct coordinates; contacts between coincident labels or involving zero edges can tie.

## Evidence

[X-MB-001's independent check and perturbation](../counterexamples/X-MB-001-noncrossing-not-two-opt.md) and the [rounded witness](../counterexamples/X-MB-002-rounded-unique-crossing.md) give exact tests and a pinned rerun command. The old [proper-crossing-only artifact](../routes/MB/artifacts/verify_t_mb_001c.py) is retained for provenance, not used by the replacement verifier.

## Counterexamples

The $0,3,2,1$ collinear tour of [T-MB-005](T-MB-005-exact-uncrossing-and-contacts.md) is optimal despite disjoint overlapping segments. A perpendicular pair of distinct diameters of radius 1 yields removed sum $4$ and either inserted sum $2\sqrt2<4$, refuting the purported antipodal equality. [X-MB-002](../counterexamples/X-MB-002-rounded-unique-crossing.md) gives a unique rounded crossing optimum.

## Status

2026-12-02: refuted and superseded as a whole; the classical proper-crossing exclusion and the exact improvement of the old eight-point witness survive on the independent replacement arguments.

## Dependencies

Replacement proof chain: [D-MB-002](../definitions/D-MB-002-embedded-tours-and-admissible-two-opt.md) → [T-MB-005](T-MB-005-exact-uncrossing-and-contacts.md) → [T-MB-006](T-MB-006-rounded-uncrossing-margins.md). Instances have their own independently checkable records above.

## Implications

Do not cite the Round 2 clauses (a′)/(a″), the claimed full simplicity of the old example, or the old record's wrapped “proved” status. This also supersedes the MB summary of those clauses in the shared [Round 2 index](../INDEX-ROUND2.md), which remains historical.

## Open Questions

Formal V audit of admissibility, contact degeneracies, the two concrete witnesses, and the sharp rounding margins. No old lune result is a dependency.

## Correction history

**2026-12-02 — Round 3 (original wording preserved below).**

> No $T\in\mathcal{T}^\*$ contains two disjoint edges whose closed segments contain a point interior to **both** (in particular: no proper crossing, and no "collinear overlap").

False for collinear overlap; correct for proper crossings, and also for a noncollinear T-junction. See [T-MB-005](T-MB-005-exact-uncrossing-and-contacts.md).

> then $T'=T\setminus\{ab,cd\}\cup\{ac,bd\}$ is again optimal and $c(T')=c(T)$

False in the stated antipodal-diameter case. Both geometric pairings strictly reduce length; there is no neutral proper crossing, so the proposed termination argument for tie swaps is moot. The comparison of squared sums in the old proof does not imply the comparison of sums (e.g. $1+4=2+3$ but $1^2+4^2\ne 2^2+3^2$). A law-of-cosines comparison of the two alternatives is not a proof about their common baseline.

> Each is a Hamiltonian cycle
>
> holds for both reconnections that are single cycles.

In cyclic order $a,b,\ldots,c,d,\ldots$, only $ac,bd$ gives a different Hamiltonian cycle. $ad,bc$ closes each path separately or duplicates an existing edge. See [D-MB-002](../definitions/D-MB-002-embedded-tours-and-admissible-two-opt.md) and [T-MB-005](T-MB-005-exact-uncrossing-and-contacts.md).

> non-crossing (0 proper crossings among all 28 pairs, checked in exact integer arithmetic)
>
> and no crossing is involved at any stage.

Zero **proper** crossings is correct; the original fixed witness has an endpoint-on-interior contact of disjoint edges and an adjacent overlap. [X-MB-001](../counterexamples/X-MB-001-noncrossing-not-two-opt.md) distinguishes the two meanings and gives a one-unit coordinate change proving the stronger counterexample with actual simplicity and the same gain. Its exhaustive cost comparisons also certify the best neighbour of the original placement.

> A complete explicit integer instance is **not** given here; the claim is marked **conjecture** until an instance is verified.

Replaced, not assumed: [X-MB-002](../counterexamples/X-MB-002-rounded-unique-crossing.md) gives four integer points and all three undirected tours; [T-MB-006](T-MB-006-rounded-uncrossing-margins.md) proves when strict rounded improvement does hold.

## Review Notes

Unreviewed supersession. The older [false interpreter alarm](../routes/MB/INTEGRITY-WARNING.md) is already retracted; it cannot validate any of the geometry claims.
