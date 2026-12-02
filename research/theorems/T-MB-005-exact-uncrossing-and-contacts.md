# T-MB-005 — Exact planar uncrossing with the admissible pairing and its equality cases

- **Type:** Theorem
- **Route:** M-B
- **Owner:** math-geom (Round 3)
- **Date:** 2026-12-02
- **Status:** proved
- **Strength:** proved
- **Provenance:** [REDISCOVERED] Classical proper uncrossing and 2-opt; no priority claim for the explicit equality classification. For the move see Brodowsky, Hougardy & Zhong, [*The Approximation Ratio of the k-Opt Heuristic for the Euclidean Traveling Salesman Problem*, §2](https://arxiv.org/html/2109.00069v2#S2).
- **Review:** reviewed-by-AUD-V-003 (PASS, mathematical statement)
- **Dependencies:** [D-MB-002](../definitions/D-MB-002-embedded-tours-and-admissible-two-opt.md); replaces exact-distance parts of [T-MB-001](T-MB-001-uncrossing.md).

## Statement

Let $T$ contain edges $ab,cd$ with four distinct labels in cyclic order $a,b,\ldots,c,d,\ldots$. Write $G=|ab|+|cd|-|ac|-|bd|$ for its one admissible gain. If $x\in[a,b]\cap[c,d]$, then $G\ge0$, with equality precisely if $x\in[a,c]\cap[b,d]$. The same criterion holds for the geometric comparison with $ad,bc$, but that is **not** a tour reconnection. Explicitly:

| Contact of removed segments | Exact gain for the two alternative endpoint matchings, before applying tour admissibility |
|---|---|
| Proper crossing | Both strictly positive, **including** diagonals that are different diameters of the same circle |
| Noncollinear T-junction, both segments nonzero | Both strictly positive |
| Nonzero collinear overlap of length $L>0$ | $2L$ for matching the left endpoints together and the right endpoints together; $0$ for the other matching |
| Single-point contact of two nonzero collinear segments | Both $0$ |
| Shared endpoint position on different supporting lines (both nonzero, different labels at the contact) | Strict if the matching pairs the two coincident labels; $0$ otherwise |
| Contact involving a zero edge | Both $0$ |

In particular every **exact** 2-opt-local tour (hence every exact optimum) excludes proper crossings and noncollinear T-junctions of label-disjoint edges; it need not exclude collinear overlap or contacts at coincident positions. Locality is the set of inequalities $G\le0$ over all label-disjoint removal pairs, not a test on both geometric matchings. Absence of proper crossings, and even simplicity, does not imply 2-opt-locality ([X-MB-001](../counterexamples/X-MB-001-noncrossing-not-two-opt.md)).

## Assumptions

Exact Euclidean distance in the plane; complete undirected graph on at least four labels, coordinates not necessarily distinct. Applies to label-disjoint removal pairs only, not adjacent-edge backtracking as a 2-opt move. The objective is not rounded. The new tour is not required to satisfy any other geometric or candidate-set constraint.

## Motivation

Make the classical pruning fact correct without general position and without confusing which matching is a tour. The distinction is essential for ties and for interface moves that depend on incidence/order.

## Derivation

**Feasibility.** The cut leaves paths $b\ldots c$ and $d\ldots a$. Joining $a$ to $c$ and $b$ to $d$ gives one Hamiltonian cycle (reverse the first path relative to the original traversal). Joining $a$ to $d$ and $b$ to $c$ closes the paths independently, or attempts a duplicate edge if a path has one edge. See [D-MB-002](../definitions/D-MB-002-embedded-tours-and-admissible-two-opt.md).

**Gain.** At any common point $x$, $|ab|=|p_a-x|+|x-p_b|$ and analogously for $cd$. For $uv$ put $D_x(u,v)=|p_u-x|+|x-p_v|-|uv|$. Thus $G=D_x(a,c)+D_x(b,d)$. The Euclidean triangle inequality gives each term nonnegative, with equality exactly when $x\in[u,v]$ (including either endpoint or the singleton). Swapping $c,d$ gives the corresponding identity for the other matching.

For two different supporting lines, a replacement pairing whose two positions are both different from $x$ has a strictly positive deficit: the vectors from $x$ lie on different lines. At a proper crossing this affects all replacement edges, regardless of arm lengths. At an endpoint-on-interior noncollinear contact it affects one replacement edge of each matching. At a common-coordinate endpoint contact it affects the edge between the two noncontact endpoints if and only if the two coincident labels are paired together. For a zero edge at $x$, both new edges are incident to $x$ in coordinates, so both deficits vanish even when the other edge is zero too.

For two intersecting nonzero collinear segments, choose signed arc-length coordinates on their line and write $[\ell_1,r_1],[\ell_2,r_2]$. With $L=\min(r_1,r_2)-\max(\ell_1,\ell_2)\ge0$, their original sum minus the like-endpoint sum is

$$r_1+r_2-\ell_1-\ell_2-|r_1-r_2|-|\ell_1-\ell_2|=2L.$$

The left-to-right matching has sum $(r_1-\ell_2)+(r_2-\ell_1)$, equal to the original sum, since overlap or touching implies both terms are nonnegative. This treats both containment and partial overlap, as well as equality of endpoints. In particular, for positive overlap, traversal of both edges in the same direction along their line admits the strict matching; opposite directions admit the tied matching. An optimum, or any 2-opt-local tour, cannot have a strictly improving admissible move, so the exclusions are direct, with no tie or crossing-count iteration needed.

## Evidence

The argument is analytic. The [Round 3 verifier](../../tsp/routes/mb_geom/verify_round3.py) and [output](../routes/MB/artifacts/round3-uncrossing.json) additionally check six labelled four-point contact fixtures with rational segment parameters or one-dimensional projections, and exact integer bounds for gain comparisons. These fixtures are not an exhaustive scan of configurations.

## Counterexamples

- On a line, take the positions of $a,b,c,d$ in tour order to be $0,3,2,1$. Edges $ab,cd$ overlap on $[1,2]$; the legal matching ties, the illegal one reduces the pair cost by $2$. The tour cost $6$ is optimal: the two arcs of any cycle from position $0$ to $3$ each have length at least $3$.
- At $(p_a,p_b,p_c,p_d)=((0,0),(1,0),(0,1),(0,0))$, the same tour order has a noncollinear endpoint contact for $ab,cd$, and the legal matching ties. This tour costs $2+\sqrt2$, the triangle perimeter; shortcutting one copy of $(0,0)$ in any tour gives the triangle and cannot increase cost, so the displayed cost is optimal. For a zero-edge contact, positions $1,1,0,2$ on a line in that order similarly attain the diameter lower bound $4$.
- See [X-MB-002](../counterexamples/X-MB-002-rounded-unique-crossing.md) for failure of ordinary proper-crossing exclusion under integer rounding.

## Status

`proved` (2026-12-02), scoped by [AUD-V-003](../audits/AUD-V-003-round-3-geometry-ensembles-and-faces.md). Legal splice and all exact-distance contact cases; not rounded costs.

## Dependencies

[D-MB-002](../definitions/D-MB-002-embedded-tours-and-admissible-two-opt.md) for the embedding and 2-opt conventions. Equality in the ordinary Euclidean triangle inequality is the only geometric input. No lune or Delaunay assumption.

## Implications

In an exact complete-tour feasibility test, properly crossing edges are mutually incompatible in every optimum, not individually excluded as candidate edges. With noninjective coordinates or collinearity, general segment intersection alone is not a sound incompatibility test.

## Open Questions

Have V independently enumerate the two cyclic orientations for the collinear and coincident-label fixtures and derive the sign table. Next research test: for a straight separator, characterize order types of multiple crossings of that separator that force an improving admissible splice even when the tour segments do not cross **each other**.

## Review Notes

[AUD-V-003](../audits/AUD-V-003-round-3-geometry-ensembles-and-faces.md) independently accepted: Legal splice and all exact-distance contact cases; not rounded costs.
