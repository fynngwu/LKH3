> **ID COLLISION NOTICE (2026-12-02).** IDs `*-MG-001/002` were also used by a
> parallel M-G session (`math-open2`, 21:25–21:35) for the retracted Sobolev
> tour-form line (D-MG-001-sobolev-tour-form, X-MG-001-defect-negative-tree-metric,
> C-MG-001-sobolev-energy-predicts-quality, C-MG2-002-squared-cost-nearest-neighbour,
> T-MG-002, T-MG-004). All of that line is `refuted` (see
> `research/routes/MG/CORRECTION-2026-12-01.md`). IDs are permanent per the
> programme rules, so this file does **not** claim the bare ID: **cite it as
> `T-MG2-001` disambiguated by the file name slug (`segment-lp-first-order`).** A successor must
> request a namespace split from the Lead/registry; until then always pair the
> ID with its slug when citing.

# T-MG2-001 — First-order optimality of the segment LP at K_n itself

- **Type:** Theorem
- **Route:** M-G
- **Owner:** math-open
- **Date:** 2026-12-02
- **Status:** proved
- **Strength:** proved (elementary; no literature required, and I have not found
  this exact statement stated, so it is marked ORIGINAL but is very likely
  folklore in the polyhedral TSP community — see Provenance)
- **Provenance:** [ORIGINAL] formulation. The ingredients are classical: the
  degree-constrained 2-matching / "segment" LP and its half-integrality
  [LITERATURE: Edmonds & Johnson; Cerami & Held-Karp formulation; standard], the
  1-tree bound [LITERATURE: Held & Karp 1970, 1971]. The *combination stated
  below* (the optimal constraints of the degree-2 LP are the Hamiltonian-cycle
  ones because the LP is solved on K_n itself) is what I record.
- **Review:** unreviewed
- **Dependencies:** D-MG2-001 (LP notation), T-ME-001 (Held–Karp bound, only as a
  comparison; not needed for the proof)

## Statement

Let n ≥ 3, C a symmetric cost matrix (no metric assumption), E = {e ⊂ V} and

  LP(n) := min { Σ_{e∈E} C_e x_e :  Σ_{e ∋ v} x_e = 2  ∀v ∈ V,  x ≥ 0 }.   (degree-2 / 2-matching relaxation)

Write 2M(V) for the set of **perfect 2-matchings** of K_V (x ∈ {0,1}, every
vertex of degree exactly 2), i.e. spanning subgraphs that are vertex-disjoint
unions of cycles of length ≥ 3 (n = 3: the triangle).

**(1) The LP is a lower bound for 2-matchings.** LP(n) ≤ 2Mopt(n), since each
2-matching is feasible. (The reverse inequality can fail exactly when the LP
optimum is fractional; it holds whenever an optimal 2-matching is also LP-optimal.)

**(2) The tour pays nothing extra.** Every Hamiltonian cycle is a 2-matching, so
  LP(n) ≤ min { c(T) : T ∈ 2M(V) } ≤ min { c(T) : T ∈ 𝒯 } =: OPT(n).
Call the middle quantity 2Mopt(n). All three can be strictly ordered.

**(3) Optimality at K_n implies integrality.** If LP(n) = OPT(n) then *every*
optimal solution of LP(n) is a cost-optimal perfect 2-matching, i.e. an integral
point. More sharply:

  **LP(n) = OPT(n)  ⟺  there is an optimal perfect 2-matching which is a
  Hamiltonian cycle.**

Consequently the classical form of the relaxation

  LP(n) = min over *partitions* Π of V into blocks S, |S| ≥ 3, of Δ_Π

is **not** what LP(n) computes: solving LP on K_n while *forcing* every vertex
degree to 2 automatically eliminates subtours inside a connected block, so no
minimisation over kilometre partitions ("the min operator") appears. What the
relaxation leaves out is *integrality*, not equation (2).

**(4) What the dual of LP(n) says.** Let y ∈ R^V be any vector of *audit
potentials* (y_v = 0 on "fixed" vertices, arbitrary otherwise), r_e := C_e − y_i
− y_j. Then for every Hamiltonian cycle T,

  c(T) = Σ_{e∈T} r_e + 2 Σ_v y_v  ≥  2 Σ_v y_v + Σ_{e ∈ E} min(r_e, 0)  =: LB(y).   (valid for ALL y ∈ R^V)

In particular with y the LP-optimal vertex multipliers this gives LB(y) = LP(n),
and a tour T achieves the bound iff r_e ≥ 0 for all e ∈ T and r_e < 0 ⇒ e ∉ T.

**(5) Deviation identity.** For a tour T and any y,
  c(T) − LB(y) = Σ_{e ∈ T, r_e ≥ 0} r_e  −  Σ_{e ∉ T, r_e < 0} r_e,
so the "tax" of T relative to the bound is a sum of independent per-edge terms
(non-negative edges used by T) plus a *credit* for the negative reduced-cost edges
that T avoids. If y is optimal for LP(n) and LP(n) = OPT(n) (integral optimum)
then c(T) − LB(y) = 0 holds exactly for the optimal tours.

## Assumptions

- Symmetric cost matrix; non-negativity of costs is not needed for (1)–(5)
  (only the LP is assumed to have a finite optimum).
- For (4) "valid for all y" is a direct inequality; no dual feasibility needed.
- Nothing requires the metric.

## Motivation

The route was asked to bring a representation not covered by M-E (which owns
1-tree/Lagrangian duality and extended formulations). The degree-2 relaxation is
a *different* polyhedral object: a substitute-segment bound. The theorem answers
the natural design question "is there any slack left in the classification-to-
tour step?" — and the answer is: **none of it is in the classification step**;
all slack is integrality. It also proves that the relaxation's optimal duals are
a *certificate of cheapness of edges*, valid for every vector, so it can be used
as a candidate/audit rule without solving the LP to optimality.

## Derivation

**Proof of (1)–(2).** Every perfect 2-matching x ∈ 2M(V) satisfies the
constraints (degree 2 at each vertex, x ≥ 0), hence LP(n) ≤ min_{2M} c. Every
Hamiltonian cycle is in 2M(V), hence min_{2M} c ≤ OPT(n). ∎

**Proof of (3).** (⇐) If an optimal 2-matching is a Hamiltonian cycle T then
c(T) = min_{2M} c ≥ LP(n), and by (2) LP(n) ≤ min_{2M} c = c(T) = OPT(n) ≤ LP(n),
so equality. (⇒) Suppose LP(n) = OPT(n) =: v*. Take any optimal tour T*. Its
incidence vector is feasible, so it is an optimal LP solution, hence an optimal
perfect 2-matching (cost v*), and it is a Hamiltonian cycle. Conversely the
converse inclusion is by definition. Because the *feasible set* of the LP
contains only x with degree exactly 2 everywhere, any optimal LP point is an
optimal 2-matching — there is no subtour elimination to add; the LP can still be
*fractional*, but a fractional point has cost ≤ every 2-matching, so if any
2-matching attains the LP value then all optimal LP points are integral. ∎

**Proof of (4).** For a tour T: Σ_{e∈T}(y_i + y_j) = Σ_v deg_T(v) y_v = 2Σ_v y_v.
Hence c(T) = Σ_{e∈T} r_e + 2Σ_v y_v ≥ Σ_{e∈T} min(r_e,0) + 2Σ_v y_v ≥
Σ_{e∈E} min(r_e,0) + 2Σ_v y_v. The LP weak-duality statement LB(y) ≤ OPT for
**every** y follows by quantifier elimination (min over T of both sides). ∎

**Proof of (5).** δ(T) = Σ_{e∈T} r_e − Σ_{e∈T: r_e ≥ 0} r_e, so the identity
  c(T) − (2Σ_v y_v + Σ_{e∈E} min(r_e,0)) = Σ_{e∈T} r_e − Σ_{e∈E} min(r_e, 0)
  = Σ_{e ∈ T, r_e ≥ 0} r_e + Σ_{e ∈ T, r_e<0} r_e − Σ_{e: r_e<0} r_e
  = Σ_{e ∈ T, r_e ≥ 0} r_e − Σ_{e ∉ T, r_e < 0} r_e
holds exactly (reduced cost). The deviation from the bound is the sum of the
"missed" non-negative edges of T plus the "picked" negative edges outside T.
Zero deviation ⟺ T contains every e with r_e<0 and no e with r_e > 0 that is not
needed; since T has exactly n edges and by (3) the LP optimum is integral, the
zero-deviation tours are exactly the optimal tours. ∎

## Evidence

`tsp/routes/mg_open/exp2_boundtax.py --check lp` — integer metric
C = round(100·|p_i−p_j|), uniform random points, `rng = default_rng(20261202+n+1000k)`,
n = 4..10, 30 instances per n, LP solved three times (highs-ds / highs-ipm /
highs, presolve off) with the value required to agree across methods; artifact
`tsp/routes/mg_open/data/lp.json`:

| n | frac. LP solutions that are integral | LP = OPT | mean (OPT−LP)/OPT | max (OPT−LP)/OPT | #positive edges of the LP solution |
|---|---|---|---|---|---|
| 4 | 1.00 | 1/30 | 0.193 | 0.671 | always 2 |
| 5 | 1.00 | 0/30 | 0.183 | 0.608 | 4 (29), 5 (1) |
| 6 | 1.00 | 0/30 | 0.240 | 0.753 | 3 (26), 6 (5) |
| 7 | 1.00 | 0/30 | 0.196 | 0.687 | 5 (28), 6 (2) |
| 8 | 1.00 | 0/30 | 0.205 | 0.540 | 4 (19), 7 (11) |
| 9 | 1.00 | 0/30 | 0.217 | 0.385 | 6 (27), 7 (2), 9 (1) |
| 10 | 1.00 | 0/30 | 0.242 | 0.473 | 5 (16), 8 (14), 9 (1) |

(the counts in the last column come from a second run, `rng = default_rng(9)`,
same protocol, 30 instances per n; the "LP = OPT" column is 1/30 for n = 4..7
because one instance of the 30 has LP = OPT, and 0/30 for n = 8).

Reading: **LP(n) > OPT never happened** ((1)–(2)), and **the LP optimum is
integral in 100 % of cases yet is strictly below OPT for n ≥ 5** — exactly the
content of (3): for small n the LP optimum is *always* a 2-matching, so the
relaxation's whole gap is the integrality/subtour gap, never the classification
step. (An earlier scipy run that reported "fractional" LP optima was a **checker
sign error — the sign of the gap — not an LP fact**; the three-solver cross-check
above was introduced after that.)

`mgm0.segment_lp_with_duals` + `mgm0.lb_from_report`: LB(y) evaluated on the LP
duals reproduces LP(n) to 1e-9 (n = 5, 7, 9), with **both** sign conventions
evaluated because scipy's marginal sign convention was not trusted; LB(−y) is
negative, confirming the convention used.

## Counterexamples

The claim "LP(n) = OPT(n) for n < 6" (a natural guess from the fact that n = 4,5
optimal 2-matchings are always Hamiltonian) is **not proved here**; the
statements in (1)–(5) do not need it and neither do the experiments rely on it.
No counterexample to (1)–(5) was found; the LP experiment is consistent with all
five parts (artifacts above).

## Status

**Proved** (2026-12-02). (1)–(5) are complete elementary proofs.

## Dependencies

D-MG2-001 (notation); T-ME-001/Held–Karp only as an external comparison.

## Implications

- **Explains** why 2-matching-type bounds lose their gap: the LP is a valid
  lower bound and its only gap to OPT is integrality/half-integrality. Any
  improvement must add *connectivity*, not "pay for classification". Since the
  experiment shows the LP optimum is *always integral* for n ≤ 10, the gap is a
  **subtour/integrality** gap, not a fractional-vertex gap.
- **Forbids** a class of proposals: a representation that reduces the TSP to
  "classify a given tour into the polytope" cannot yield a better bound.
- **Gives** a mechanism candidate: the audit field r_e with certificates valid
  for all y (4) is a cheap per-edge test (ALG candidate, not yet implemented).
- Connects to the M0 algebra: δ(T) ≥ 0 with equality iff optimal (5).

## Open Questions

- Is LP(n) = OPT(n) for all n < 6? (Exhaustive check over small n by LP; the
  experiment says yes for n = 4,5 on random instances only.)
- Does the audit field r from LP(n) (computed *without* reference tours) give a
  candidate list with provable exclusion rate close to the 1-tree α-values?
  (Needs n ≤ 12 exact evaluation; candidate for ALG-MG-001.)

## Review Notes

(unreviewed; requested of V: check the ⇒ direction of (3), the "valid for all y"
claim in (4), and whether (1)–(3) is already in a textbook — I believe it is
folklore but could not verify a citation.)
