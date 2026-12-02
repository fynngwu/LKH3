# L-MC-002 — Same-tour dependence and iid replica-overlap variance

- **Type:** Lemma
- **Route:** M-C
- **Owner:** agent-7 (MC Round 3)
- **Date:** 2026-12-02
- **Status:** proved
- **Strength:** proved
- **Provenance:** [REDISCOVERED] elementary Bernoulli and independent-copy identities; no novelty claim
- **Review:** reviewed-by-AUD-V-003 (PASS, mathematical statement)
- **Dependencies:** D-MC-001; supersedes L-MC-001 and the derivation in E-MC-006

## Statement

Let $T,U$ be iid tours of any one law $P$. Write $X_e(T)=1[e\in T]$,
$p_e=E X_e$, $p_{ef}=E[X_eX_f]$ (including $p_{ee}=p_e$), and let
$Y_e=X_e(T)X_e(U)$, $O=|T\cap U|=\sum_e Y_e$. Then

- $E O=\sum_e p_e^2$ and $E O^2=\sum_{e,f}p_{ef}^2$ (ordered pairs including diagonal).
- Same-tour $C_{ef}=p_{ef}-p_ep_f$; replica $K_{ef}=\operatorname{Cov}(Y_e,Y_f)
  =p_{ef}^2-p_e^2p_f^2=C_{ef}(p_{ef}+p_ep_f)$. Their signs agree, but their magnitudes need not.
- $\sum_f C_{ef}=0$ for each $e$; $\operatorname{Var}(O)=\sum_{e,f}K_{ef}$ need not vanish.
- For uniform support $\{\tau_+,\tau_-\}$, set $c=|\tau_+\cap\tau_-|$, $d=|\tau_+\triangle\tau_-|$.

  | Edge classes (diagonal included) | $C_{ef}$ | $K_{ef}$ |
  |---|---:|---:|
  | both in the same exclusive class $\tau_+\setminus\tau_-$ or $\tau_-\setminus\tau_+$ | $1/4$ | $3/16$ |
  | in opposite exclusive classes | $-1/4$ | $-1/16$ |
  | either edge constant on the support | $0$ | $0$ |

  $O=n$ or $c$ with probability $1/2$ each, hence $E O=n-d/4$ and $\operatorname{Var}(O)=d^2/16$.

## Assumptions

Undirected Hamiltonian cycles, each identified with its $n$ edges, on a fixed labeled graph, $n\ge 3$.
No metric or uniformity assumption except in the explicit uniform two-tour clause.
The two draws are independent **with replacement**, not necessarily different tours.

## Motivation

Separate within-tour dependence, overlap dependence, and the distinct-pair statistic.
A nonzero variance or nonzero $C_{ef}$ does not, on its own, prove non-identifiability from first marginals.

## Derivation

Independence of the two *tour draws* gives $E Y_e=p_e^2$ and
$E(Y_eY_f)=E(X_e(T)X_f(T))E(X_e(U)X_f(U))=p_{ef}^2$.
Expand $O$ and $O^2$ and subtract $(E O)^2$. Also
$\sum_f C_{ef}=\operatorname{Cov}(X_e,\sum_f X_f)=\operatorname{Cov}(X_e,n)=0$.
For two tours, the two exclusive classes have size $d/2$; with $X=1[T=\tau_+]$,
indicators in those classes are $X$ and $1-X$. Replica indicators in them are
$1[T=U=\tau_+]$ and $1[T=U=\tau_-]$, exclusive events with mass $1/4$ each.
These Bernoulli tables give the signs and the constant cases. Summing $K$ gives
$2(d/2)^2(3/16)-2(d/2)^2(1/16)=d^2/16$, independently agreeing with the two-point law of $O$.

**Genuine independence.** A pair of Bernoulli indicators is independent iff its
co-occurrence factors (one cell plus the marginals determines its $2\times2$
table). Thus under iid tour draws $X_e,X_f$ are independent iff $Y_e,Y_f$ are,
for distinct $e,f$. More generally the equivalence for mutual independence on
any fixed family follows from $P(Y_e=1\ \forall e\in S)=P(X_e=1\ \forall e\in S)^2$
for each subset $S$: square roots preserve the factorization of all-presence
probabilities; inclusion–exclusion recovers every binary pattern. All $X_e$
cannot be pairwise independent unless the law is a point mass: then the constant
sum would otherwise have variance $\sum_e p_e(1-p_e)>0$. If one instead imposes an
off-tour independent Bernoulli model, the iid replica variance is
$\sum_e p_e^2(1-p_e^2)$, generally **not** zero. For a non-point-mass tour law, $O$
is nonconstant since iid identical and iid distinct tours both have positive probability.

For uniform support of $m>1$ distinct tours, $P(T=U)=1/m$, and
$E[O\mid T\ne U]=(mE O-n)/(m-1)$. At $m=2$ this is precisely $c$, or $d/4$
below the iid mean; at $m=1$ the conditional quantity is undefined, not zero.
A point mass has iid overlap $n$. The identity also applies within one empirical
law if one resamples *with replacement*; it is not an assertion about independence
of the original runs. Independent, non-identically distributed draws replace
squares with products of the two laws' marginals; dependent draws need not factor.

## Evidence

[E-MC-008](../empirical-findings/E-MC-008-round3-overlap-recheck.md) compares direct ordered edge-set intersections
with inclusion counts at $n=6,9,12,16$. In its two-tour witness $c=2,d=8$:
$E O=4$, $\operatorname{Var}(O)=4$, and every signed class entry was checked directly.

## Counterexamples

[T-MC-001](../theorems/T-MC-001-low-order-ensemble-identifiability.md) constructs
laws with identical first marginals but different overlap variance ($r=2$).
At $m=2$ the iid overlap law depends only on $n,d$; the exclusive-class partition
is not determined by the $p_e$ vector alone for arbitrary two-atom laws. In the
$r=2$ switch construction the even and odd supports each have two atoms; they
have the same $p_e$ and overlap law but the two selected one-edges co-occur with
probability $1/2$ on the even support and $0$ on the odd support.

## Status

`proved` (2026-12-02), scoped by [AUD-V-003](../audits/AUD-V-003-round-3-geometry-ensembles-and-faces.md). Signed single-tour and iid replica covariance, moments, independence, and distinct-pair convention.

## Dependencies

D-MC-001 for incidence conventions; L-MC-001/E-MC-006 are historical sources,
not imported proof steps; T-MC-001 only for the examples.

## Implications

A replica mean needs only first marginals, variance can use second marginals,
and covariance signs must be read at the correct level. Do not diagnose a
sampling or indexing bug before ruling out comparison of different pair laws.

## Open Questions

Check the signed class table and the off-diagonal/diagonal conventions independently in V;
then ask which low-order subset marginals identify structure under a stated family of laws.

## Review Notes

[AUD-V-003](../audits/AUD-V-003-round-3-geometry-ensembles-and-faces.md) independently accepted: Signed single-tour and iid replica covariance, moments, independence, and distinct-pair convention.
