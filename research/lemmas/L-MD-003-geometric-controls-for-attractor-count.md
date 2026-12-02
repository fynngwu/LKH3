# L-MD-003 — Strict convex and collinear controls under a specified improvement threshold

- **Type:** Lemma
- **Route:** M-D
- **Owner:** route-md (Round 3)
- **Date:** 2026-12-02
- **Status:** proved
- **Strength:** proved
- **Provenance:** [REDISCOVERED] elementary uncrossing and line-cut counting; scoped here to exact costs and tolerance, no priority claim.
- **Review:** reviewed-by-AUD-V-003 (PASS, mathematical statement)
- **Dependencies:** [D-MD-001](../definitions/D-MD-001-tour-state-space-and-2opt-move-graph.md), [L-MD-001](L-MD-001-deterministic-descent-basins.md), [L-MD-002](L-MD-002-minimax-and-activation-barriers.md)

## Statement

For distinct points and full undirected 2-opt (`n≥5`): (i) if each point is a vertex of a strictly convex Euclidean polygon and `ε=0`, the perimeter is the unique 2-opt attractor and optimum. At arbitrary fixed `ε>0` this is false even at scale one. (ii) For distinct collinear points with minimum consecutive spacing `g>0`, exact Euclidean costs and `0≤ε<2g`, the `2^(n−3)` attractors are exactly the optimal tours. They are connected by cost-neutral 2-opt edges, hence have pairwise `β=0` in the full graph.

## Assumptions

Exact real distances, not rounded TSPLIB costs. An improvement must be strictly larger than `ε`. Strict convexity here excludes any collinear triple of boundary vertices. No claim about general weakly convex configurations or arbitrary positive tolerance on a line.

## Motivation

Give a genuine geometry control without claiming small-`n` observations prove a universal growth law. Repair the strictness/tolerance confusion in C-MD-002 A and E-MD-001 F4–F5.

## Derivation

(i) An undirected tour other than the boundary uses a chord `uv`. Both open boundary arcs between `u,v` contain vertices. The complementary tour path `u→v` visits both arcs, so two consecutive interior vertices on opposite arcs form an edge properly crossing `uv`. At the crossing, strict triangle inequality along each broken segment shows **both** interleaved endpoint pairings have smaller sum than the two crossed lengths (each uses two noncollinear subsegments). Of the two new pairings, only one reconnects the two cut paths into a tour, and that one is therefore strictly improving. This also applies to a regular polygon: ties between some tour costs do not make a proper crossing neutral. Perimeter uniqueness follows because a global optimum exists on the finite space and is an attractor. For positive tolerance, take `p_i=(i/4, δ(i/4)^2)`, `i=0,…,4` and `0<δ<ε/5`. A tangent to the parabola leaves all other points strictly above, so all five are hull vertices. Each length lies between its projection length and that length plus `δ`. Every line-optimal tour therefore has cost at most `C_line+5δ` and no neighbour can cost less than `C_line`. By (ii) at least four tours remain `ε`-fixed even though the exact optimum in the plane is unique.

(ii) Order points by coordinate. Each consecutive gap `g_i` is crossed an even number `k_i≥2` of times; `c(T)=Σ_i k_i g_i`. If `k_i>2`, orient the tour and choose two edges both directed across the cut from left to right; there are at least two because net crossings cancel. These edges `l₁r₁,l₂r₂` have four distinct endpoints. The tour-preserving 2-opt reconnection `l₁l₂,r₁r₂` (reverse the intervening path) gains `2(min(r₁,r₂)−max(l₁,l₂))≥2g_i`. Any attractor thus has exactly two crossings per gap. Split the tour into two paths between the extreme points, orient both left-to-right; each crosses every gap at least once. Exactly two crossings in total mean each crosses each gap exactly once, i.e. both paths are monotone. Conversely each assignment of interior points to two monotone paths attains the lower bound `2Σg_i`. There are `2^(n−2)` assignments and swapping paths identifies precisely pairs, giving `2^(n−3)` unordered tours.

For plateau connectivity, encode the two paths by the ordered list of interior-vertex path bits, fixing the first bit by choosing path labels. At a gap strictly between interior vertices, cut one forward edge from each path crossing that gap. Their left endpoints differ (there is an interior vertex to the left) and right endpoints differ (there is one to the right). Exchange their right suffixes: the original tour traverses the two path edges in opposite directions, so the cross reconnection is its valid 2-opt move, and the two new paths are still monotone. This flips all bits strictly after that gap. These suffix flips generate all bits other than the first (a single interior bit flip is the difference of two consecutive suffix flips, with the final suffix a single bit). The full optimal plateau is connected.

## Evidence

Pure proofs, including an exact coordinate family for the `ε>0` exception. Cached circle and line controls in [E-MD-001](../empirical-findings/E-MD-001-exact-2opt-landscape-statistics.md) are finite floating-point checks, not needed by the proof.

## Counterexamples

Part (i) gives the thin strictly convex counterexample at every positive tolerance; hence unit coordinate scale alone does not imply a uniform positive gain gap. Part (ii) needs distinct points and a lower spacing margin for positive tolerance.

## Status

`proved` (2026-12-02), scoped by [AUD-V-003](../audits/AUD-V-003-round-3-geometry-ensembles-and-faces.md). Strictly convex exact-scope statement and collinear count, tolerance and plateau clauses.

## Dependencies

D-MD-001 defines legal moves. L-MD-001 fixes the operator-independent attractor predicate; L-MD-002 gives the implication of plateau paths for `β`.

## Implications

A convex negative control requires exact improvement or a certified gain margin. Degenerate line growth counts equally optimal tours, not barriers between distinct cost levels; it is not an estimate for uniform planar instances.

## Open Questions

What are the weakest exact boundary/collinearity assumptions that still force unique `ε=0` attraction for hull-boundary point sets of nonzero area? Seek an explicit minimax or local test on exact rational-coordinate thin instances for positive thresholds.

## Review Notes

[AUD-V-003](../audits/AUD-V-003-round-3-geometry-ensembles-and-faces.md) independently accepted: Strictly convex exact-scope statement and collinear count, tolerance and plateau clauses.
