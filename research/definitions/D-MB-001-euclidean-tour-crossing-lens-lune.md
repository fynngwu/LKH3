# D-MB-001 — Round 2 crossing and proximity terminology (superseded)

- **Type:** Definition
- **Route:** M-B
- **Owner:** math-geom
- **Date:** 2026-12-02 (correction; original 2026-12-01)
- **Status:** refuted (the original geometric identifications and assertions)
- **Strength:** proof-sketch (historical; do not use the old formulas)
- **Provenance:** [REDISCOVERED] Historical vocabulary at base `eea38e6eabcbac2f37303d8b8da8bf82fc76e787`; source for the standard lune convention below: Adamatzky, [*On excitable β-skeletons*, §2](https://arxiv.org/html/1007.0054#S2).
- **Review:** unreviewed
- **Dependencies:** None. Replacement for tour and exchange conventions: [D-MB-002](D-MB-002-embedded-tours-and-admissible-two-opt.md).

## Statement

Use [D-MB-002](D-MB-002-embedded-tours-and-admissible-two-opt.md) for labelled planar tours, exact and rounded cost, contact terminology, and 2-opt. No Round 3 proof depends on a lune, a proximity-graph theorem, or a legacy predicate from this record.

For future **terminology only**, with distinct positions $a,b$, let $B(z,r)$ be the closed disk of radius $r$ and $d=|ab|$. The closed Gabriel exclusion region is the *diameter disk* $B((a+b)/2,d/2)$. The closed relative-neighbourhood exclusion region is the *lens* $B(a,d)\cap B(b,d)$. In the standard lune-based convention for $1\le\beta\le2$, intersect the two disks of radius **$\beta d/2$** centred at $a+(\beta/2)(b-a)$ and $b+(\beta/2)(a-b)$; these are the above regions at $\beta=1,2$ respectively. With the closed convention an edge is retained if no third point belongs to the region, including its boundary. These definitions do not assert containment of an optimal tour. $\beta<1$, other boundary conventions, and legacy code fixes are deferred.

## Assumptions

The two locations defining a proximity region are distinct planar points and the disc tests are closed. [D-MB-002](D-MB-002-embedded-tours-and-admissible-two-opt.md) gives the separate label and position assumptions for tour results, which can allow repeated locations.

## Motivation

Prevent an invalid geometric radius or membership test from being used as an exact optimal-edge filter.

## Derivation

For the first standard disk the condition $|x-a-(\beta/2)(b-a)|^2\le(\beta d/2)^2$ simplifies to $|x-a|^2\le\beta(x-a)\cdot(b-a)$. The second condition is this formula with $a,b$ exchanged and **the same $\beta$**. In particular the $\beta=1$ diameter disk test is $|ax|^2+|xb|^2\le |ab|^2$. For $\beta'\ge\beta$ in the above range, the displacement of each centre is $(\beta'-\beta)d/2$, exactly the increase of radius. By the triangle inequality each smaller disk embeds into its corresponding larger one, so the standard lunes are nested, and the empty-lune edge sets are nested in the reverse direction.

## Evidence

No numerical data needed for this correction; the [primary-source convention](https://arxiv.org/html/1007.0054#S2) and elementary disk algebra suffice. The legacy [exact predicates](../../tsp/routes/mb_geom/exact.py), [vectorized predicates](../../tsp/routes/mb_geom/mbgeom.py), and [stale selftest](../../tsp/routes/mb_geom/selftest.py) are **not certified** by this correction. In particular the legacy lune predicates do not implement the radius and second test above; the Round 3 verifier does not import them.

## Counterexamples

For $a=(0,0), b=(2,0), x=(1,3/2)$, each of $|ax|^2,|bx|^2$ is $13/4<4$: $x$ is in the relative-neighbourhood lens, but its squared distance from the midpoint is $9/4>1$, outside the Gabriel disk. Distinct labels and distinct endpoint positions still allow a T-junction; see [X-MB-001](../counterexamples/X-MB-001-noncrossing-not-two-opt.md).

## Status

2026-12-02: original record superseded; geometry/2-opt vocabulary moved to [D-MB-002](D-MB-002-embedded-tours-and-admissible-two-opt.md). All old sharp-lune/containment claims and predicates are withheld pending separate proof and review.

## Dependencies

None for the elementary corrections. [D-MB-002](D-MB-002-embedded-tours-and-admissible-two-opt.md) replaces the tour vocabulary without relying on these proximity regions.

## Implications

Do not use predecessor proximity tests as exclusion certificates. Scope the distinction between geometry and cycle feasibility with [T-MB-005](../theorems/T-MB-005-exact-uncrossing-and-contacts.md) before considering a separate proximity rule.

## Open Questions

If the proximity line resumes, first verify a standard integer disk predicate against independent centred-disk calculations at $\beta=1,3/2,2$, including boundaries. Only then test candidate containment hypotheses one by one; no old proposed sharp constant is an input.

## Correction history

**2026-12-02 — Round 3 (original wording preserved below).**

> Intersections at endpoints are impossible for disjoint edges;

False for endpoint-on-interior contact even with distinct coordinates, or at common coordinates of different labels. See [D-MB-002](D-MB-002-embedded-tours-and-admissible-two-opt.md).

> when the other reconnect is guaranteed to be two cycles.

The other new perfect matching never completes a Hamiltonian cycle; it attempts to close each remaining path, possibly by repeating a one-edge path's edge instead of making a simple cycle. See [D-MB-002](D-MB-002-embedded-tours-and-admissible-two-opt.md).

> *Gabriel lens* $L(a,b)= B(a,|ab|)\cap B(b,|ab|)$
>
> $L_\beta(a,b)= B\Big(A_\beta,\beta|ab|\Big)\cap B\Big(B_\beta,\beta|ab|\Big).$
>
> and the same inequality with $\beta$ replaced by $(2-\beta)$  $(\ast_2)$.

These conflate the Gabriel diameter disk with the relative-neighbourhood lens, double the standard disk radii, and replace the radius parameter in the second test when only the centre changes. The correction above is deliberately limited to the standard closed $1\le\beta\le2$ convention.

> $L_\beta$ is **not** monotone in $\beta$

Not the standard lune family above: centre movement is compensated by radius growth. Neither this correction nor the earlier non-nestedness suggestion licenses any optimal-tour filter. Previously mentioned future MB IDs are not existing proofs.

## Review Notes

Pending V; especially check boundary conventions before any future comparison with another route's proximity graphs.
