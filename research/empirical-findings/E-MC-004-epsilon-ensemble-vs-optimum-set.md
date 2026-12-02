# E-MC-004 — Edge mass outside optimal support in uniform epsilon bands

- **Type:** Empirical Finding
- **Route:** M-C
- **Owner:** struct-stats (historical); agent-7 (Round 3 correction)
- **Date:** 2026-12-02
- **Status:** numerically-supported (finite design; solver extrapolation withdrawn)
- **Strength:** numerical
- **Provenance:** [ORIGINAL] historical enumeration, compact Round 3 recount
- **Review:** unreviewed
- **Dependencies:** D-MC-002; E-MC-003; E-MC-008

## Statement

For the finite E-MC-003 design, let $p_e^0$ be the uniform optimum marginal and
$P_0(\epsilon)=n^{-1}\sum_{e:p_e^0=0}P_{U_\epsilon}(e\in T)$, the fraction of
edge-occurrences in the **uniform full band** outside all optimal tours.
Recorded absolute widths are `round(0.01 L*)` and `round(0.02 L*)` (not ceilings).

| Active family | $P_0$ at 1%, median [range] | $P_0$ at 2%, median [range] |
|---|---:|---:|
| uniform | 0 [0, 27.5]% | 11.1 [0, 33.0]% |
| clustered | 29.2 [2.3, 47.2]% | 39.2 [12.5, 52.0]% |
| jittered grid | 0% | 14.8 [0, 16.7]% |
| grid, `tie_rich`, convex, circle | 0% | 0% |

Grid, `tie_rich`, convex and circle have unchanged tour counts at both recorded
widths, so equality of bands with OPT follows by nesting. Uniform has growing
bands in some rows already at the first width. No conclusion about LKH weighting.

## Assumptions

111 active E3 rows, symmetric nearest-integer Euclidean cost, undirected cycles,
$n\le12$, no reported truncation. Percentages summarize this fixed design,
not population estimates.

## Motivation

A small cost tolerance does not ensure that the uniform band matches uniform
OPT in edge support or weights. It also does not make it a solver law.

## Derivation

Count all edges in the band tours not in the union of OPT edge sets, divide by
$n\,|\mathrm{NO}(I,\epsilon)|$. $P_0(0)=0$ and if $P_0(\epsilon)>0$ then some
nonoptimal tour contains a nonoptimal-support edge. The converse need not hold:
in the strict metric on four vertices with one edge of weight 2 and all others
of weight 3, the two optimum tours of cost 11 cover all six edges. The third
costs 12, so $U_1\ne U_0$ even though $P_0(1)=0$. No weighting transfer from
$U_\epsilon$ follows for a differently weighted law supported in the band.

## Evidence

[Active E3 artifacts](../routes/MC/artifacts/), independently summarized in
[E-MC-008](E-MC-008-round3-overlap-recheck.md) and the [Round 3 artifact](../routes/MC/artifacts/round3-mc-exact.json).
No new solver runs. Raw historical family distributions are not republished.

## Counterexamples

Finite clustered rows witness positive mass on nonoptimal-support edges despite
small cost tolerance. A constant pair-overlap or low-order marginal match
between laws would not by itself validate a model; see
[T-MC-001](../theorems/T-MC-001-low-order-ensemble-identifiability.md) for scope.

## Status

Numerically-supported exact-band summaries, 2026-12-02 Round 3 scope correction.

## Dependencies

[D-MC-002](../definitions/D-MC-002-band-boltzmann-and-observed-laws.md),
[E-MC-003](E-MC-003-exact-optimal-ensemble.md),
[E-MC-008](E-MC-008-round3-overlap-recheck.md).

## Implications

Edge frequency in a near-optimal band is not a certificate of optimal edge
membership. Support disagreements do not transfer to LKH probabilities.

## Open Questions

Use separate dev/validation instance sets to test whether cost-conditioned solver
weights agree with $U_\epsilon$ on predeclared edge-pair or module events.

## Correction history

- **2026-12-02, Round 3.** Remove “att532 lattice | 64 | 0.00 % | 0.00 %” and
  “grid/att532 at 1 % (and even 2 %)”: the historical family was 1-D and its
  21 E3 rows are void as 2-D claims. Replacements: [L-MC-003](../lemmas/L-MC-003-exact-collinear-ensemble.md)
  and [E-MC-008](E-MC-008-round3-overlap-recheck.md), including active `tie_rich`.
- **2026-12-02, Round 3.** Withdraw “Small ε on clustered geometry = (B)-like
  immediately” and “cost spread 0.037 % — already ≥ the 1 % band”. A spread
  across observed runs is not an optimality gap, and 0.037% is less than 1%.
  The “expect ~30 %” transfer to u5k, and “is 0 only if T0 is optimal” for the
  support statistic, are not justified. Use [D-MC-002](../definitions/D-MC-002-band-boltzmann-and-observed-laws.md)
  for distinct laws and [E-MC-008](E-MC-008-round3-overlap-recheck.md) for the
  limited artifact summary. The “⌈1 % L*⌉, ⌈2 % L*⌉” conventions and old
  clustered 2% range were also corrected from the tracked data.

## Review Notes

Pending V.
