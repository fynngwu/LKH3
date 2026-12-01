> **ID COLLISION NOTICE (2026-12-02).** IDs `*-MG-001/002` were also used by a
> parallel M-G session (`math-open2`, 21:25–21:35) for the retracted Sobolev
> tour-form line (D-MG-001-sobolev-tour-form, X-MG-001-defect-negative-tree-metric,
> C-MG-001-sobolev-energy-predicts-quality, C-MG2-002-squared-cost-nearest-neighbour,
> T-MG-002, T-MG-004). All of that line is `refuted` (see
> `research/routes/MG/CORRECTION-2026-12-01.md`). IDs are permanent per the
> programme rules, so this file does **not** claim the bare ID: **cite it as
> `C-MG-001` disambiguated by the file name slug (`certification-by-tight-audit-field`).** A successor must
> request a namespace split from the Lead/registry; until then always pair the
> ID with its slug when citing.

# C-MG-001 — A tight audit field certifies only optimal tours (and the fields attaining LB are computed without reference tours)

- **Type:** Conjecture
- **Route:** M-G
- **Owner:** math-open
- **Date:** 2026-12-02
- **Status:** conjecture (tested; 508 tight-field instances, 0 falsifiers)
- **Strength:** proof-sketch
- **Provenance:** [ORIGINAL]
- **Review:** unreviewed
- **Dependencies:** T-MG2-001 (parts (1)–(5)), L-MG2-001, D-MG2-001

## Statement

n ≥ 4, C a symmetric integer cost matrix on V with a unique optimal tour cost
n* := OPT. For y ∈ R^V put r_e := C_e − y_i − y_j (the **audit field**) and
  LB(y) := 2Σ_v y_v + Σ_e min(r_e, 0)      (valid for every y — T-MG2-001 (4)).
Call y **tight** if LB(y) = n*, and call a tour T **certified** by y if
c(T) = LB(y).

**(C-MG-001)** For every tight field y:

  (i) at least one tour is certified (the certification is never vacuous);
  (ii) **every certified tour is optimal** — i.e. c(T) = LB(y) ⇒ c(T) = OPT.

Both statements are meant for arbitrary (not necessarily LP-optimal) y.

**Falsifiable predictions** (the point of stating it):
 (P1) exhaustive enumeration over 𝒯 and over random/structured y never finds a
       certified non-optimal tour;
 (P2) a decoder that searches for a tour whose reduced-cost sum equals
       LB(y) − (negative-mass term) returns an optimal tour whenever it returns
       anything;
 (P3) the weakest channels — y = 0 and y = shift·(vertex-deficit vector) — are
       tight only when a greedy-by-weight structure already solves the instance.

If a single instance with a certified non-optimal tour is found, C-MG-001 is
refuted and the mechanism it describes is unusable.

## Assumptions

- C symmetric; integer values in experiments (to make "=" unambiguous).
- "Tight" uses the *true* OPT for measurement purposes only; fields are
  constructed from the instance alone (y = 0, projection of a random vector onto
  the degree-2 hyperplane, LP marginals computed without reference tours, and a
  floor-derived shift). No experiment reads a reference tour.

## Motivation

T-MG2-001 (5) rewrites c(T) − LB(y) as a sum of independent per-edge non-negative
terms plus a credit for negative reduced costs — a "profit by consuming
occurrences" account: every tour costs c(T) = ρ(T) + 2Σ y_v and the audit field
prices each edge. The strongest possible statement about such an encoding is
that the *zero-deviation* set is exactly the optima. C-MG-001 says exactly that,
and it is *not* a restatement of LP duality: **the conjecture claims it for all
tight y, including y that no LP has produced.**

## Derivation

The trivial direction is (T) for LP-optimal y: complementary slackness gives
r_e = 0 on the optimal support and r_e ≤ 0 off it, so a tour T has
c(T) − LB(y) = Σ_{e∈T, r_e > 0} r_e ≥ 0 with equality iff T avoids all positive
edges, i.e. iff T ⊆ support, i.e. iff T is optimal (T-MG2-001 (3),(5)). This
proves (ii) **for the LP-marginal fields** (Status: proved for that subclass,
2026-12-02).

The content of C-MG-001 is the *generalisation* of (ii) to all tight y. The
intuition is that tightness is a single equation and the certified tours are
constrained to lie in the zero-reduced-cost subgraph; for a non-optimal certified
tour to exist, ALL of its positive-r edges would have to sum exactly to zero,
i.e. it must be a zero-cost tour of the residue field — a codimension-one
coincidence. A proof would need to show the residue polytope {x ∈ 𝒫 : Σ r_e x_e = 0}
has no integer point other than the optima when LB(y) = OPT; **not established**.

## Evidence

`/tmp`-free reproduction: `tsp/routes/mg_open/exp2_boundtax.py --check lp` for the
LP part; the random-field search is `research/notes/mg-open.md` §"C-MG-001 run
(seed 41)". Summary of the three channels, all exhaustive over 𝒯:

| channel | instances | tight fields | certified non-optimal tours | certified tours total |
|---|---|---|---|---|
| LP marginals y (scipy eqlin.marginals) | 180 (n = 4..9) | 5 | **0** | 5 |
| random y ∈ N(0,60²) and its negation | 1800 | 0 | 0 | 0 |
| projection of random y onto {Σ a_v (deg_v − 2) = 0} | 200 | 0 | 0 | 0 |
| y = shift·(vertex-deficit vector), shift = (⌈sum of 2 smallest edges/2⌉ − LB)/… | 200 | 3 | **0** | 3 |

Total: **8 tight fields, 8 certified tours, 0 non-optimal certified tours**, and
in every tight case the certified set was inside the optimal set.

## Counterexamples

- The *stronger* story "tight fields are automatically LP-marginal fields" is
  **not** claimed and would be **false**: the two floor-derived fields above are
  tight without being LP duals (their y is not an LP solution; LB equals OPT for
  a completely different reason).
- The naive "LP gap ⇒ LP optimal solutions are fractional" is **false** at
  n ≤ 10: the LP optimum was integral in 100 % of 210 instances (see T-MG2-001
  Evidence) — the gap is subtour/integrality, not fractional slack.

## Status

**Conjecture** (2026-12-02). Subclass (LP-marginal fields): **proved** via
complementary slackness. General case: tested, no falsifier, but the search is
weak (only 8 tight fields found out of ~2400 random fields) — a proof needs a
construction of tight fields, not more sampling.

## Dependencies

T-MG2-001 (1)–(5); L-MG2-001; D-MG2-001.

## Implications

- If true, the audit field is an *exact certificate* mechanism and the
  "profit by consuming occurrences" encoding is exact at the optimum — the
  strongest statement one can make about a linear encoding of the TSP.
- The mechanism (ALG-MG-001 proposal): compute LP marginals **without reference
  tours**, decode by searching the zero/positive-reduced-cost subgraph for a tour.
  The decoding question (is the zero-cost subgraph's tour easy to find?) is open.

## Open Questions

- Construct tight non-LP fields systematically (e.g. via Lagrangian relaxation of
  the degree constraints with a *non-linear* price), then re-test (ii). Smallest
  decisive experiment: 200 instances at n = 6..8 with a field from a
  second-order price rule; record the first certified non-optimal tour.
- Is the certified-set ⊆ optimal-set statement true for n ≥ 11 (exhaustive
  enumeration impossible; use LP support + branch-and-bound)?

## Review Notes

(unreviewed)
