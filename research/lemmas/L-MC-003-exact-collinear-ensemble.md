# L-MC-003 — Exact collinear multiplicity and marginals

- **Type:** Lemma
- **Route:** M-C
- **Owner:** agent-7 (MC Round 3)
- **Date:** 2026-12-02
- **Status:** proof-attempt
- **Strength:** proof-sketch
- **Provenance:** [REDISCOVERED] elementary ordered two-path count; source not established, no novelty claim
- **Review:** unreviewed
- **Dependencies:** D-MC-001, E-MC-003/E-MC-006 (motivating mislabeled rows only)

## Statement

For $n\ge3$ distinct points with $x_0<\cdots<x_{n-1}$ and exact distances
$|x_i-x_j|$, the optimum is $L^*=2(x_{n-1}-x_0)$, with $m=2^{n-3}$ undirected
optima. The same support persists for $0\le\epsilon<2\min_i(x_{i+1}-x_i)$.
For an edge $(i,j)$, $i<j$, its uniform optimal probability is

- $2^{-(j-i)}$ if both endpoints are interior;
- $2^{-(j-i-1)}$ if exactly one endpoint is extreme;
- $2^{-(n-3)}$ if both endpoints are extreme.

In particular every edge occurs in some optimum; no edge has probability $3/4$.

## Assumptions

Exact additive line metric, distinct points, a complete symmetric graph. Includes
integer points on a single vertical line with integer spacings (nearest-integer
rounding then has no effect). Does not cover rounding of arbitrary line distances
that destroys additivity, nor approximate collinearity or a genuine 2-D lattice.

## Motivation

The alleged `att532`-style 2-D construction measured the first column only.
Preserve the valid 1-D mathematics without treating the archived runs as evidence
for genuine 2-D geometry or actual TSPLIB att532.

## Derivation

Write $g_i=x_{i+1}-x_i>0$ and $C_i(T)$ for the number of tour edges crossing
between indices $\le i$ and $>i$. Each edge's length is the sum of the gaps it
crosses, so $c(T)=\sum_i g_i C_i(T)$. A cycle crosses every such nontrivial cut a
positive even number of times, at least twice. The sorted path and its endpoint
closing edge attain $C_i=2$ for all $i$. Any other crossing count is at least
four and contributes an excess of at least $2\min_i g_i$.

An optimum splits into two paths from $0$ to $n-1$, each crossing every gap at
least once and hence exactly once. Along either path, a backwards step would
force at least three crossings of some gap (forward, backward, then forward to
arrive at $n-1$), so both paths are increasing. Conversely any division of the
$n-2$ interior vertices between two increasing paths gives such a cycle. The
ordered assignments are identified exactly in complementary pairs (swapping the
paths); none equals its own complement. This yields $2^{n-3}$.

Assign independent fair path labels to interior vertices; each undirected optimum
has exactly two equally likely labelings. Two interior endpoints are adjacent on
their common path iff they agree in label and all intermediate vertices disagree
with that label. If only one endpoint is interior, only the intermediate vertices
are constrained. Both extremes form an edge iff all interior vertices take the
same label, giving the three claims.

## Evidence

[E-MC-008](../empirical-findings/E-MC-008-round3-overlap-recheck.md) and the
[exact summary](../routes/MC/artifacts/round3-mc-exact.json): independent full
permutation enumeration on $x_i=i^2+i$, $n=3\ldots9$, checks each $p_e$; all 21
quarantined archive rows match $L^*=200(n-1)$, $m$, and the exact $\sum_e p_e^2$
for equally spaced $x_i=100i$, including their unchanged narrow bands.
Archive agreement checks the line interpretation; it does not undo quarantine.

## Counterexamples

No counterexample under the assumptions in the bounded check. Outside the
assumptions, nearest-integer distances at $x=(0,0.1,0.2,1)$ make each of the
three undirected cycles cost 2, rather than preserving the exact two optima.
A genuine 2-D exact product ensemble is a separate construction,
[T-AUX-001](../theorems/T-AUX-001-grid-chain-product-ensemble.md).

## Status

2026-12-02: full elementary argument supplied, no known gap, pending independent V review.
The programme labels remain `proof-attempt` / `proof-sketch`.

## Dependencies

No previous measurement is needed for the proof. D-MC-001 fixes the uniform-law
and undirected-count conventions.

## Implications

The old exponential multiplicity is 1-D, not an empirical dimensional scaling law.
For M-D this counts exact optimum edge sets, **not** the number of strict-improvement
2-opt attractors or the outcome under a floating tie tolerance.

## Open Questions

Independently check the path-complement argument, then compare exact collinear
optima with 2-opt local optima under a stated strict-gain/tie convention (M-D).

## Review Notes

Pending V; test both the equality case and the endpoints' marginal exceptions.
