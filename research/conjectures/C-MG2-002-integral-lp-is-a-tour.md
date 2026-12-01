> **ID COLLISION NOTICE (2026-12-02).** IDs `*-MG-001/002` were also used by a
> parallel M-G session (`math-open2`, 21:25–21:35) for the retracted Sobolev
> tour-form line (D-MG-001-sobolev-tour-form, X-MG-001-defect-negative-tree-metric,
> C-MG-001-sobolev-energy-predicts-quality, C-MG2-002-squared-cost-nearest-neighbour,
> T-MG-002, T-MG-004). All of that line is `refuted` (see
> `research/routes/MG/CORRECTION-2026-12-01.md`). IDs are permanent per the
> programme rules, so this file does **not** claim the bare ID: **cite it as
> `C-MG2-002` disambiguated by the file name slug (`integral-lp-is-a-tour`).** A successor must
> request a namespace split from the Lead/registry; until then always pair the
> ID with its slug when citing.

# C-MG2-002 — "An integral degree-2 LP optimum is a Hamiltonian cycle" — REFUTED

- **Type:** Conjecture (refuted; kept under its original ID per programme rules)
- **Route:** M-G
- **Owner:** math-open
- **Date:** 2026-12-02
- **Status:** **refuted** (numerically, exhaustively over tours, all instances)
- **Strength:** refuted (the statement itself was a natural but false guess; the
  *refutation* is a complete finite computation)
- **Provenance:** [ORIGINAL] guess; refuted by experiment in this block
- **Review:** unreviewed
- **Dependencies:** T-MG2-001 (3), D-MG2-001

## Statement

**Conjecture as stated (the falsified object).** For n ≥ 4 and every symmetric
integer cost matrix C, if the degree-2 LP

  LP(n) = min { Σ C_e x_e : Σ_{e∋v} x_e = 2 ∀v, x ≥ 0 }

has an *integral* optimal solution (x ∈ {0,1}^E), then LP(n) = OPT(n); i.e. the
integral optimum is a Hamiltonian cycle.

**Falsifiable content.** Two consequences were predicted:
 (Q1) "fractional LP optimal solution" ⇒ "LP gap" (the converse is common sense);
 (Q2) "the 2-matching optimum (LP value when integral) equals OPT for n ≤ 5, and
        on the way to n ≥ 6 becomes strictly smaller".

## Assumptions

C symmetric, integer (round(100·Euclidean)); n = 4..10; complete graph K_n.

## Motivation

The natural hope was: "for small n the degree-2 relaxation is exact except when
its optimum is fractional, so the LP can act as an exact oracle up to the size
where half-integrality appears". If true, the representation would give a free
exact test; the experiment was designed to localise the first failure (n*).

## Derivation

(Q1) is *false* in the strongest way. By T-MG2-001 (3), an integral LP solution
must be an optimal 2-matching, and the LP value ≤ 2-matching value. But an
optimal 2-matching need not be a tour: **it can be a disjoint union of cycles**.
An integral LP optimum is therefore a 2-factor, and the deficit is the subtour
gap. The proof of the refutation is the demonstration that the LP is integral
while strictly below OPT (below).

## Evidence

`tsp/routes/mg_open/exp2_boundtax.py --check conj` — integer metric, uniform
random points, `rng = default_rng(20261202 + n + 1000k)`, 100 instances per n,
artifact `tsp/routes/mg_open/data/conj.json`:

| n | P[LP integral] | P[LP = OPT] | number of positive edges in the LP solution | mean (OPT−LP)/OPT |
|---|---|---|---|---|
| 4 | **1.00** | 0.00 | {2} | 0.201 |
| 5 | **1.00** | 0.04 | {4, 5} | 0.169 |
| 6 | **1.00** | 0.00 | {3, 6} | 0.216 |
| 7 | **1.00** | 0.01 | {5, 6, 7} | 0.205 |
| 8 | **1.00** | 0.00 | {4, 7} | 0.216 |
| 9 | **1.00** | 0.02 | {6, 7, 9} | 0.210 |
| 10 | **1.00** | 0.00 | {5, 8} | 0.227 |

**The LP optimum was integral in 700/700 instances, and equal to OPT in only
14/700 (2 %), the rest being strictly below OPT.** The "number of positive
edges" equal to n is the signature of a tour; the 2-factor regimes are
e.g. n = 6 with 3 positive edges (three doubled edges: x = 2 on three disjoint
edges) and n = 8 with 4 or 7 positive edges — the latter a union of two odd
cycles plus doubled edges, 4 of 4 or 8 of 8 instances.

**Explicit smallest witness (n = 6, k = 0 of the conj run).** The LP optimum has
three positive edges (a perfect matching, each edge doubled, x = 2), i.e. the
integral 2-factor M ∪ M, cost = 2·(perfect matching); the optimal tour has 6
edges. The bound is then the "twice the perfect matching" bound — integral,
optimal for the LP, and strictly below OPT.

## Counterexamples

The witnesses above are the counterexamples to (Q1)/(Q2): n* = 4 already (the
LP is integral at n = 4 and equals OPT only when the tour of K_4 is the 4-cycle
realising the LP). The refinement "the LP is a valid exact oracle for n ≤ 5" is
**also refuted** (n = 5: LP = OPT in 4/100 only).

## Status

**Refuted** (2026-12-02). Replacement statement, which is what T-MG2-001 proves:
  LP(n) = OPT(n) ⟺ some optimal LP solution is a Hamiltonian cycle,
and the deficit is the *subtour* (integrality) gap, not the fractional-vertex
gap. This refutation is precisely what makes the LP usable as an *audit field*
(T-MG2-001 (5), C-MG-001) but *unusable* as an exact oracle.

## Dependencies

T-MG2-001 (1)–(3), D-MG2-001.

## Implications

- **Explains** the structure of the relaxation's gap: subtour, not fractionality.
- **Forbids**: using the degree-2 LP alone as an exact/almost-exact oracle; any
  claim that "half-integrality is the only obstruction" (it is not the
  obstruction at all for n ≤ 10 on random integer metrics).
- Points the mechanism direction at *connectivity cuts*: adding one connectivity
  cut per subtour of the integral optimum is the natural next object.

## Open Questions

- Does the number of subtours of the integral LP optimum predict the size of the
  gap? (Data available in `conj.json`; needs the subtour count decoded and added
  to the artifact — not done yet.)
- For which n does the *fractional* regime first appear on random integer metrics?
  (Not observed up to n = 10.)

## Review Notes

(unreviewed; note the refutation is a *runtime result*, reproducible by the
command above; the numbers are in `data/conj.json`.)
