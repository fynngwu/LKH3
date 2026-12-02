# T-MC-001 — Near-optimal tour laws with identical low-order edge marginals

- **Type:** Theorem
- **Route:** M-C
- **Owner:** agent-7 (MC Round 3)
- **Date:** 2026-12-02
- **Status:** proved
- **Strength:** proved
- **Provenance:** [REDISCOVERED] standard parity and finite exponential-family arguments; the Hamiltonian realization is constructed here, with no claim of priority
- **Review:** reviewed-by-AUD-V-003 (PASS, mathematical statement)
- **Dependencies:** D-MC-002; L-MC-002 for first/second overlap moments

## Statement

For every integer $r\ge2$, there is a strict symmetric integer metric on $n=3r$
vertices with a unique optimum and an absolute $\epsilon=r$ band of exactly
$2^r$ undirected tours. Its relative band width can be arbitrarily small.
Writing $P_0=U_\epsilon$ for its true uniform full-band law, there are laws
$P_t$, $0<|t|<1$, of **the same full support** such that:

1. Every joint distribution of up to $r-1$ edge indicators is identical under
   $P_0$ and $P_t$; an explicit $r$-edge inclusion probability differs.
2. With independent draws from each respective law, the first $r-1$ raw moments
   of $O=|T\cap U|$ agree, but $E_{P_t\otimes P_t} O^r-E_{P_0\otimes P_0} O^r=t^2r!$.
   In particular $r=2$ disproves variance determination by first marginals for
   arbitrary band-supported laws, and $r=3$ disproves determination of the
   whole overlap law by all pair marginals.

**Identification boundary.** On the *same labeled tour universe*, exact first
marginals **do** identify a law within the class of uniform full additive
sublevel sets (including $U_0$, even comparing different cost vectors and
thresholds). They also identify a law within the class of finite additive
Boltzmann laws on a common fixed support. Neither statement identifies the
unknown cost vector or implies stability or efficient reconstruction.

## Assumptions

Complete undirected graph; no Euclidean embedding assumed. Distances here have
strict triangle inequalities for distinct vertices. Overlap draws are iid WITH
replacement. $P_t$ is a mathematical reweighting, not a measured solver law.

## Motivation

Determine precisely what equal edge frequencies can hide in near-optimal
ensembles, without conflating a full additive band with an arbitrary elite pool.

## Derivation

**Metric and exact band.** With indices modulo $r$, make anchors $v_i$ and
private vertices $a_i,b_i$ for each pair $v_i,v_{i+1}$. Allowed edges at gadget $i$
are $v_i a_i,v_i b_i,a_i b_i,a_i v_{i+1},b_i v_{i+1}$. Give all allowed edges
cost $M$ except $v_i b_i$ at $M+1$; give every other edge cost $2M-1$, with
integer $M\ge r+2$. Then the largest edge is less than twice the smallest,
proving the strict triangle inequalities. Any tour using a disallowed edge costs
at least $nM+(M-1)>nM+r$.

An allowed Hamiltonian cycle must use $a_i b_i$: otherwise both private vertices
use both anchors, closing a proper 4-cycle ($n\ge6$). If $a_i b_i$ is used,
attaching both private vertices to the same anchor would close a proper 3-cycle.
Thus gadget $i$ is an anchor-to-anchor path with exactly two orders, labeled
$x_i=0$ for $(v_i,a_i,b_i,v_{i+1})$ and $x_i=1$ for its private-vertex swap.
All choices combine into one Hamiltonian cycle following the cyclic sequence
of anchors (for $r=2$, the two internally disjoint anchor-to-anchor paths form
one cycle). Distinct choices give distinct edge sets, since $v_i b_i$ records
$x_i$. The cost is $nM+|x|$; $x=0$ is the unique optimum, and the full
$\epsilon=r$ band is the binary cube. Its relative width is $1/(3M)$.

**Matched low-order marginals.** Put $\chi(x)=(-1)^{|x|}$ and
$P_t(x)=2^{-r}(1+t\chi(x))$. The parity signs sum to zero. For $|t|<1$ all
atoms are positive. Every proper coordinate projection is uniform: summing out
any missing bit cancels the parity term. Each edge indicator is constant or
depends on only one bit, so any $r-1$ edges depend on a proper projection.
The event that all edges $v_i b_i$ occur is $x=(1,\dots,1)$, whose probability
changes by $2^{-r}t(-1)^r$. For rational $t=1/2$ the tilt is also realizable as
an empirical multiset (even atoms appear three times, odd atoms once); no
assertion is made that LKH produces it.

**Overlap.** Two cycles share the edge $a_i b_i$ in each gadget and share its
other two edges iff their bits agree. With $Z=X\mathbin{\oplus}Y$ for iid
bit vectors, $O=3r-2|Z|$. For fixed $z$,

$$P_t(Z=z)=\sum_x P_t(x)P_t(x\oplus z)=2^{-r}(1+t^2\chi(z))$$

because $\chi(x\oplus z)=\chi(x)\chi(z)$ and the linear parity terms sum to zero.
Hence the overlap mass at $3r-2j$ is $2^{-r}{r\choose j}(1+t^2(-1)^j)$.
In the difference of expectations of $O^s$, the alternating sum is $(-1)^r$
times the $r$th forward difference of the polynomial $(3r-2j)^s$ at zero.
One difference lowers the polynomial degree by one and multiplies its leading
coefficient by its prior degree (binomial expansion). Thus the sum is zero for
$s<r$ and equals $2^r r!$ for $s=r$, giving the claim. For $r=2,t=1/2$, the
equal mean is 4 and the variance changes from 2 to $5/2$.

**Why neither a second true band nor a second Gibbs law can give this example.**
Let $A,B$ be two nonempty full additive sublevel sets with equal marginal vectors;
relabel them so $|A|\le |B|$. Let $g(T)=w_A\cdot x(T)-\lambda_A$ for the
threshold defining $A$. On $A$, $g\le0$ and $U_B(T)-U_A(T)\le0$; on $A^c$,
$g>0$ and $U_A(T)=0$. If $B\ne A$ then $B\setminus A$ is nonempty and
$\sum_T g(T)(U_B(T)-U_A(T))>0$. Equal incidence expectations and equal total
mass instead make the sum zero. Hence $A=B$.
For two Boltzmann laws $P,Q$ on a common finite support, higher than zero
probabilities everywhere there give
$\log P-\log Q=-(\theta_P-\theta_Q)\cdot x-\log Z_P+\log Z_Q$, with
$\theta=\beta w$. Therefore $\sum_T(P-Q)\log(P/Q)=0$ if first marginals match.
Each summand is nonnegative by strict monotonicity of log and vanishes iff
$P(T)=Q(T)$. Thus $P=Q$. The uniform-band and Gibbs arguments operate within
their respective classes; they are not statements for arbitrary supported laws.

## Evidence

[Exact verifier](../../tsp/analysis/struct/mc_round3_verify.py) / [summary](../routes/MC/artifacts/round3-mc-exact.json).
Without references or a solver, enumerate all $T$ with $c(T)\le nM+r$ for
$(r,M)=(2,4),(3,5),(4,11),(5,101)$, $n=6,9,12,15$. Check against full permutation
enumeration for $n\le9$ and independently count weighted edge subsets and direct
pair overlaps, including self-pairs. At $t=1/2$, verified $r$th moment differences
$1/2,3/2,6,30$ and equal lower moments. Rerun:

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 taskset -c 10 python -B tsp/analysis/struct/mc_round3_verify.py
```

## Counterexamples

Explicit above. A stronger proposed claim (two different *genuine* uniform
full-band laws sharing exact $p_e$) is impossible by the separating-threshold proof.
Two opposite parity-conditioned laws alone do not witness overlap non-identifiability:
they have the same overlap distribution (sign of $t$ disappears under replication).

## Status

`proved` (2026-12-02), scoped by [AUD-V-003](../audits/AUD-V-003-round-3-geometry-ensembles-and-faces.md). Metric cube, parity tilt, overlap moments and both structured-law identification clauses. No solver-law claim.

## Dependencies

[D-MC-002](../definitions/D-MC-002-band-boltzmann-and-observed-laws.md) for law
classes. [L-MC-002](../lemmas/L-MC-002-signed-replica-overlap.md) for the mean and
second-moment interpretation only; the construction does not require prior data.

## Implications

Any method using only low-order edge subsets can miss higher-order repertoire
structure, even if it has exact marginal data and the support is one narrow band.
The Gibbs/threshold results are exact identification, not evidence that LKH
follows either model. M-F: $H_{\rm joint}(P_0)=r\ln2$ and $H_{\rm joint}(P_t)<r\ln2$
(strict concavity of entropy), but both $\sum_e h_2(p_e)$ (MC Bernoulli marginal
entropy) and $-\sum_e p_e\ln p_e$ (M-F edge-occupation proxy) are unchanged.

## Open Questions

Smallest decisive next check: find a planar-Euclidean exact near-optimal gadget
realizing a three-bit product band, or prove this exact six-vertex switch
cost pattern cannot be embedded. Separately, ask for quantitative stability of
full-band identification under small marginal perturbations.

## Review Notes

[AUD-V-003](../audits/AUD-V-003-round-3-geometry-ensembles-and-faces.md) independently accepted: Metric cube, parity tilt, overlap moments and both structured-law identification clauses. No solver-law claim.
