# E-MC-006 — Exact overlap moments on three small uniform optimum ensembles

- **Type:** Empirical Finding
- **Route:** M-C
- **Owner:** struct-stats (historical); agent-7 (Round 3 correction)
- **Date:** 2026-12-02
- **Status:** numerically-supported (table survives with covariance convention corrected)
- **Strength:** numerical (exact small-instance counts)
- **Provenance:** [ORIGINAL] historical measurement and framing; expectation identities are elementary
- **Review:** unreviewed; independently rechecked within M-C, not a V audit
- **Dependencies:** D-MC-001; [L-MC-002](../lemmas/L-MC-002-signed-replica-overlap.md); [E-MC-008](E-MC-008-round3-overlap-recheck.md)

## Statement

For two independent draws with replacement from uniform OPT, the replica
intersection size $O$ has the following moments on the reconstructed grids.
Count ordered edge pairs with $p_{ee}=p_e$ in moment formulas. Covariance maxima
for **distinct** edges are reported separately from the legacy all-entry maximum.

| Points | $n$ | $m$ | $E O$ | $E O^2$ | $\operatorname{Var} O$ | $\max_{e\ne f}|p_{ef}-p_ep_f|$ | legacy max including diagonal |
|---|---:|---:|---:|---:|---:|---:|---:|
| 3×3 square | 9 | 8 | 53/8 | 359/8 | 63/64 | 3/32 | 3/16 |
| shifted-column 4×3 | 12 | 4 | 39/4 | 387/4 | 27/16 | 3/16 | 3/16 |
| 4×4 square | 16 | 6 | 112/9 | 476/3 | 308/81 | 2/9 | 2/9 |

## Assumptions

Undirected symmetric TSP; integer-rounded Euclidean distances for the table,
see [E-MC-008](E-MC-008-round3-overlap-recheck.md) for exact coordinates.
The identities themselves require neither uniformity nor metricity, just iid
copies of one tour law. No independent-edge assumption.

## Motivation

The mean closes using only first marginals. The second moment can be computed
from pair marginals. Nonfactorization of a pair is not the same claim as
non-identifiability from the entire vector of edge marginals.

## Derivation

For each edge $X_e=1[e\in T]$, $Y_e=X_e(T)X_e(U)$. Thus
$\operatorname{Cov}(X_e,X_f)=p_{ef}-p_ep_f$ but
$\operatorname{Cov}(Y_e,Y_f)=p_{ef}^2-p_e^2p_f^2$.
$E O=\sum_e p_e^2$, $E O^2=\sum_{e,f}p_{ef}^2$, and
$\operatorname{Var}O=\sum_{e,f}(p_{ef}^2-p_e^2p_f^2)$.
See [L-MC-002](../lemmas/L-MC-002-signed-replica-overlap.md) for the complete
proof, $m=2$ signs, and genuine independence conditions. In an unconstrained
product-Bernoulli null the diagonal terms alone are generally nonzero.

## Evidence

Historical [E-MC-006-m3 artifact](../routes/MC/artifacts/E-MC-006-m3.json) and
independent [Round 3 artifact](../routes/MC/artifacts/round3-mc-exact.json).
[E-MC-008](E-MC-008-round3-overlap-recheck.md) re-enumerates all optima up to
$n=16$ and computes all $m^2$ overlap intersections directly, not from the
analytic prediction or resampling. Exact values agree with the historical
variance column. No historical Monte Carlo validation is needed or claimed.

## Counterexamples

The three rows reject pairwise factorization for some distinct edge pairs.
They are not witnesses to a collision of full marginal vectors. Such a
counterexample for general band-supported laws is in
[T-MC-001](../theorems/T-MC-001-low-order-ensemble-identifiability.md); the same
record shows that exact first marginals identify **true uniform full bands** as
laws on a fixed labeled universe. Never transfer the non-identification claim
from general band-supported laws to the latter class.

## Status

Numerically-supported exact table, Round 3 correction on 2026-12-02. Identities
are recorded separately as proof-attempts pending V.

## Dependencies

[L-MC-002](../lemmas/L-MC-002-signed-replica-overlap.md) (proof replacement);
[E-MC-008](E-MC-008-round3-overlap-recheck.md) (independent computation replacement);
[L-MC-003](../lemmas/L-MC-003-exact-collinear-ensemble.md) (line-only proof).

## Implications

The result concerns exact tour laws only, not pooled LKH outputs. A sampled
pair statistic that rejects equal indices targets a different moment.

## Open Questions

Try controlled covariances on the genuine 2-D product testbed
[T-AUX-001](../theorems/T-AUX-001-grid-chain-product-ensemble.md), with distinct
edge pairs and true iid draws stated explicitly.

## Correction history

- **2026-12-02, Round 3:** withdraw “the variance column would be 0” under
  edge independence and “with the 2-point correlations, and with nothing less”
  as an inference from these rows. The diagonal Bernoulli variances survive a
  product null; an actual tour law cannot have all edges pairwise independent
  unless deterministic. The 3×3 “0.1875” maximum included diagonal; use $3/32$
  for distinct pairs. Replace with [L-MC-002](../lemmas/L-MC-002-signed-replica-overlap.md)
  and [E-MC-008](E-MC-008-round3-overlap-recheck.md).
- **2026-12-02, Round 3:** withdraw “at m = 2 ... all covariances are computable
  from p_e alone” for arbitrary two-atom laws: class orientation is not encoded
  by the marginals, although the iid $m=2$ overlap distribution is. Scope the
  unqualified “marginals do not determine the overlap law” as in
  [T-MC-001](../theorems/T-MC-001-low-order-ensemble-identifiability.md).
- **2026-12-02, Round 3:** “Verified exactly ... 2·10⁵ random pairs” was not exact
  verification; the label and the alternate brick sample no longer support the
  table. “the corrected 2-D family gives m ∈ {1, 3}” contradicts the active data.
  Use [E-MC-008](E-MC-008-round3-overlap-recheck.md) for exact replay and artifact
  provenance, not the old samples or count range.
- **Prior collinear correction retained:** the claim “m = 2^(n−3) on the att532
  lattice” refers to a 38×14 synthetic construction sliced by `P[:n]`, which
  returned only the first column for these sizes. Quarantine the 21 E3 and 12
  E5 rows as 2-D claims. See [L-MC-003](../lemmas/L-MC-003-exact-collinear-ensemble.md)
  for the actual 1-D count and [E-MC-008](E-MC-008-round3-overlap-recheck.md) for
  the artifact check. The void archive is not evidence about TSPLIB att532.

## Review Notes

Pending V on the reconstructed brick coordinates and exact recheck.
