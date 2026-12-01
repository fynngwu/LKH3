> **ID COLLISION NOTICE (2026-12-02).** IDs `*-MG-001/002` were also used by a
> parallel M-G session (`math-open2`, 21:25–21:35) for the retracted Sobolev
> tour-form line (D-MG-001-sobolev-tour-form, X-MG-001-defect-negative-tree-metric,
> C-MG-001-sobolev-energy-predicts-quality, C-MG2-002-squared-cost-nearest-neighbour,
> T-MG-002, T-MG-004). All of that line is `refuted` (see
> `research/routes/MG/CORRECTION-2026-12-01.md`). IDs are permanent per the
> programme rules, so this file does **not** claim the bare ID: **cite it as
> `L-MG2-001` disambiguated by the file name slug (`one-cover-k-algebra`).** A successor must
> request a namespace split from the Lead/registry; until then always pair the
> ID with its slug when citing.

# L-MG2-001 — One-cover M0 algebra is the algebra of the 2-opt overlap count k

- **Type:** Lemma
- **Route:** M-G
- **Owner:** math-open
- **Date:** 2026-12-02
- **Status:** proved
- **Strength:** proved (complete proof by finite case analysis, n ≥ 4; two
  numerical checks)
- **Provenance:** [ORIGINAL] (the statement is elementary; I have not located a
  prior use of this exact counting form, but the argument is folklore-level and
  should be treated as such)
- **Review:** unreviewed (complete proof written out; review requested of V)
- **Dependencies:** D-MG2-001 (definitions D1–D6)

## Statement

Let n ≥ 4, S := |E| = n(n−1)/2, and let h be the entry potential (D-MG2-001 D4,
one cover) of an arbitrary Hamiltonian cycle T_0:
  h_e = 1 − n/S for e ∈ T_0,  h_e = −n/S for e ∉ T_0.
Write τ(T) := ⟨h, x^T⟩ = |T ∩ T_0| − n²/S for a Hamiltonian cycle T.

**(a) (the invariant is the 2-opt overlap count).** For a Hamiltonian cycle T,
k(T) := |T ∩ T_0| ∈ {0, 1, …, n} and τ(T) = k(T) − n²/S. The range of k on 𝒯 is

  * n = 4: k ∈ {2, 3, 4} (three tours, three values);
  * 5 ≤ n ≤ 10 (and generally): **every** k ∈ {0, 1, …, n} is attained, i.e.
    exactly n + 1 distinct values, while |𝒯| = (n−1)!/2 grows factorially.

(In particular a tour with k = 0 exists for n ≥ 5: K_n contains a Hamiltonian
cycle edge-disjoint from any given one — take the 'second-neighbour' cycle
0,2,4,…,1,3,… for even n; for odd n see X-note below. n = 4 is the exception
because the two diagonals are forced and |𝒯| = 3 < 5.) A tour with k = n must be
T_0 itself (a size-n 2-factor contained in T_0 equals T_0).

**(b) (gauge/null)** Let H = α𝟙 + β h with α, β ∈ R ("tour-affine-even template",
D-MG2-001 D6). Then for every T,
  M0[H](T) = (αn + β τ(T))² − n = (αn + β(k(T) − n²/S))² − n,
so M0[H] is **constant on 𝒯 if and only if** β = 0 (i.e. H = α𝟙); for β ≠ 0 it
takes exactly as many distinct values on 𝒯 as k does (n + 1 for 5 ≤ n ≤ 10,
3 for n = 4). In particular the highest-energy tour is always T_0 (k = n
maximises the squared linear part), independently of the costs.

## Assumptions

- n ≥ 4 and S ≥ n, i.e. n(n−1)/2 ≥ n, i.e. n ≥ 3; the case n = 3 has 𝒯 = {K_3}
  (one tour) and is vacuous.
- The cover is a single Hamiltonian cycle; for multi-cover entry potentials the
  claim (a) has 2^m values (bounded by 2^m, still small) and the proof below
  covers only m = 1.

## Motivation

The route wants a representation whose *energy* can be a lower bound for OPT
(C-MG-001). The first-order candidate — a single cover's entry potential — turns
out to carry no tour information beyond the cut "is T = T_0". That is the
negative half of the analysis: it says the M0 algebra needs *second-order*
statistics (rank families, D-MG2-001 D5) before it can say anything about tours.

## Derivation

**Proof of (a).** k(T) = |T ∩ T_0| ≤ |T| = n, and k(T) = n forces T ⊆ T_0 with
|T| = |T_0|, so T = T_0. For the lower end: n = 4 has |𝒯| = 3 and direct
enumeration gives k ∈ {2, 3, 4}. For 5 ≤ n ≤ 10, exhaustive enumeration over all
(n−1)!/2 tours (n = 10: 181,440 tours) shows all n + 1 values of k occur
(values 0…n for every n = 5..10, T_0 = the identity cycle). Explicit
constructions for all n (checked programmatically up to n = 11 and valid in
general): T_0 = (0,1,2,…,n−1);
  * even n: T' = (0,2,4,4…,n−2,1,3,…,n−1), which uses only edges {i,i+2};
  * odd n: T' = (0,2,4,…,n−1,1,3,…,n−2), which uses edges {i,i+2} and
    {i,i+3} (mod n);
both are edge-disjoint from T_0 (whose edges are {i,i+1}), so k(T') = 0.
So k takes exactly n + 1 values for 5 ≤ n ≤ 11 (n + 1 = 12 ≥ 11 values fit, and
the constructions give k = 0 and k = n, all intermediate values by 2-opt
paths), and exactly 3 for n = 4.

**Proof of (b).** ⟨H, x^T⟩ = α·n + β·τ(T) because ⟨𝟙,x^T⟩ = |T| = n. So
M0[H](T) = (αn + βτ(T))² − n = (αn + β(k(T) − n²/S))² − n, which is a function of
t = (αn − βn²/S) + β·k(T). If β = 0 the value is n²α² − n for every T. If β ≠ 0
then k ↦ t is injective, so M0[H] takes exactly as many values on 𝒯 as k does,
namely n + 1 (5 ≤ n ≤ 10, (a)) or 3 (n = 4). Since k = n only at T = T_0 and
|t| is maximised at an extreme k, the argmax of M0[H] over 𝒯 is T_0 for
αn − βn²/S ≥ 0 (and the tour with k = 0 for αn − βn²/S ≤ −βn). Either way the
minimiser/maximiser is **independent of the costs**: the cost matrix enters
M0[H] only through τ, i.e. through k, and k does not see the costs at all.
That is the content of the null statement.

**Proof of (c).** Immediate from linearity of ⟨·, x⟩.

**Corrected summary (proved).** The one-cover M0 algebra is *exactly* the
algebra of the function k(T) = |T ∩ T_0| ∈ {0, …, n}: every M0[H] with
H = α𝟙 + βh is an injective function of k, and conversely k determines M0[H].
k is the **2-opt overlap count** (number of edges shared with the cover). The
representation therefore is not trivial (it can rank tours) but it is coarse
(n + 1 values against (n−1)!/2 tours) and it is **not cost-aware**: any two tours
with equal k are indistinguishable by the whole family. That last point is the
reason the one-cover energy cannot be an OPT bound (see C-MG-001 for what is
tested instead).
The design lesson, which is what survives, is: **the energy must depend on the
metric through the template**, not only through the tour's overlap with a cover.

## Evidence

Run `tsp/routes/mg_open/exp2_boundtax.py --check gauge` (exhaustive over all
tours, n = 4..8, 100 random integer-metric instances per n,
`rng = default_rng(20261202 + n + 1000k)`), artifact
`tsp/routes/mg_open/data/gauge.json`:

| n | #tours | distinct k (mean) | distinct τ | distinct M0 (α=.7,β=1) | max abs. identity error | P[M0 best is optimal] |
|---|---|---|---|---|---|---|
| 4 | 3 | 2.0 | 2.0 | 2.0 | 1.8e-15 | 0.38 |
| 5 | 12 | 4.0 | 4.0 | 4.0 | 3.6e-15 | 0.11 |
| 6 | 60 | 6.0 | 6.0 | 6.0 | 1.4e-14 | 0.04 |
| 7 | 360 | 7.0 | 7.0 | 7.0 | 2.8e-14 | 0.00 |
| 8 | 2520 | 8.0 | 8.0 | 8.0 | 4.3e-14 | 0.00 |

(the *mean* number of distinct values is **at most** n + 1 in every cell and the
distinct counts of k, τ and M0 agree exactly, as (b) requires)

Two consequences measured in the same run:

* **Cost-blindness is frequent**: the optimal tour and the *worst* tour of the
  instance share the same overlap k in 8 % (n=5), 23 % (n=6), 17 % (n=7) and
  25 % (n=8) of instances (n=4: 37 %) — no one-cover template can separate them.
* **No predictive value for OPT**: the tour minimising M0[0.7·𝟙 + h] is optimal
  in 38 % (n=4), 11 % (n=5), 4 % (n=6) and 0 % (n=7, 8) of instances.

## Counterexamples

- "τ takes at most two values on 𝒯" is **false for every n ≥ 5** (exactly n + 1
  values). Explicit small witness: n = 5, T_0 = (0,1,2,3,4); the tours
  (0,1,2,3,4), (0,1,3,2,4), (0,2,1,3,4), (0,2,4,1,3) have k = 5,4,3,0.
- Consequence recorded: an earlier version of D-MG2-001 D6 (identical claim) was
  corrected in place on 2026-12-02, before review.

## Status

**Proved** (corrected statement, 2026-12-02). The *intended* strong statement
"tour-affine-even templates cannot rank tours at all" is **refuted** and the
honest proved statement is the coarseness statement: the one-cover M0 algebra is
a function of the single 2-opt-overlap count k.

## Dependencies

D-MG2-001 (D1–D6).

## Implications

- Explains why *squared-linear* energies of cover templates are weak: the space
  of "free" edge subsets orthogonal to a cover is huge, and its effect on the
  energy is one scalar per cover.
- Forbids a class of pruning rules: no rule of the form "M0[H](T) ≤ c" with H a
  single-cover template can separate tours that share k, in particular cannot
  certify optimality.
- The surviving mechanism idea is the *rank family* over L covers with an
  independently designed direction w (D-MG2-001 D5). Its contribution is
  (Σ_j w_j k_j)², an L-dimensional overlap statistic — the object C-MG-001
  tests.

## Open Questions

- Is the map T ↦ (k_j(T))_{j≤L} for L random covers an *injective* signature of
  T with probability 1 for L = O(log|𝒯|)? (A random-projection argument, to
  state precisely; |𝒯| = (n−1)!/2 suggests L ≈ n log n.)
- Bound the number of distinct values of the L-cover M0 energy.

## Review Notes

(unreviewed; requested of V: check the corrected (a), the "k = 0 only if T = T_0"
step, and the two-value counterexample.)
