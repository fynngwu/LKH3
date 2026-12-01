> **ID COLLISION NOTICE (2026-12-02).** IDs `*-MG-001/002` were also used by a
> parallel M-G session (`math-open2`, 21:25–21:35) for the retracted Sobolev
> tour-form line (D-MG-001-sobolev-tour-form, X-MG-001-defect-negative-tree-metric,
> C-MG-001-sobolev-energy-predicts-quality, C-MG2-002-squared-cost-nearest-neighbour,
> T-MG-002, T-MG-004). All of that line is `refuted` (see
> `research/routes/MG/CORRECTION-2026-12-01.md`). IDs are permanent per the
> programme rules, so this file does **not** claim the bare ID: **cite it as
> `DR-MG2-001` disambiguated by the file name slug (`what-the-representation-cannot-do`).** A successor must
> request a namespace split from the Lead/registry; until then always pair the
> ID with its slug when citing.

# DR-MG2-001 — What the M-G representation explains and what it cannot do (honest limits)

- **Type:** Derivation (limits record)
- **Route:** M-G
- **Owner:** math-open
- **Date:** 2026-12-02
- **Status:** proof-sketch (each limit is backed by a proved record or by an
  explicit computation; the "cannot" claims that are only empirical are marked)
- **Strength:** proof-sketch
- **Provenance:** [ORIGINAL] synthesis of X-MG-001, L-MG2-001, T-MG2-001, C-MG2-002
- **Review:** unreviewed
- **Dependencies:** X-MG-001, L-MG2-001, T-MG2-001, C-MG-001, C-MG2-002, D-MG2-001

## Statement

The route's chosen representation is **the algebra of the tour polytope under
its canonical (= squared-norm) inner product**: tours as 0/1 points x^T, energies
⟨H,x^T⟩² − ⟨x,x⟩ for templates H, the M0 order, entry potentials and rank
families (D-MG2-001), plus the degree-2 LP as the linear relaxation of the same
point set (T-MG2-001). This record states, one by one, what that representation
**explains**, and what it **provably cannot** do.

## Assumptions

Symmetric TSP; Euclidean where geometry is invoked (only X-MG-001 (iv) uses it).

## Motivation

The programme requires every route to state what its representation fails to
explain. Writing this down early prevents the route from accumulating a series
of true-but-inert statements (which is exactly what happened to the predecessor
scaffold).

## Derivation (the five "cannot"s)

**(i) The route cannot find a tour statistic that sees only edge lengths.**
X-MG-001: any energy of the form Q = Σ_e φ(c_e, order-free) is a function of the
*edge-length multiset*. For the predecessor's Q: Q = Σ_e c_e³/(2L²), true bracket
min c_e²/(2L) ≤ Q ≤ max c_e²/(2L) — a local quantity, blind to order, and the
claimed θ-sandwich is false. **Cannot** rank tours meaningfully, let alone
explain optimality.

**(ii) The route cannot get a bound out of squared-linear (M0) energies
without metric-dependent second-order structure.** L-MG2-001: for a single cover,
M0[H] with H = α𝟙 + βh is exactly a function of k(T) = |T ∩ T_0|, which takes
exactly n + 1 values over 𝒯 (n = 5..11) and does not depend on the costs at all.
Measured: optimum and *worst* tour share k in 8–37 % of instances (n = 4..8);
M0's best tour is optimal in 38 %, 11 %, 4 %, 0 %, 0 % (n = 4..8). **Cannot**
predict OPT.

**(iii) The route cannot improve the LP-derived bound by "re-classifying" tours
into the polytope.** T-MG2-001: every tour is a feasible LP point; the optimal
constraints at K_n are exactly the tour's; the LP optimum is never above OPT, and
the whole gap is *integrality*. C-MG2-002 measures that the integrality is not an
exceptional phenomenon: the LP optimum was integral in 700/700 instances (n ≤ 10)
and equal to OPT in 14/700 (2 %). So the remaining slac**k is subtour/connectivity**;
the representation, which is blind to connectivity beyond the degree equations,
**cannot** close it.

(iv) The route cannot make the LP/audit-field certificate *frequent* enough to
be a decoder. C-MG-001: the deviation identity
c(T) − LB(y) = Σ_{T∋e, r_e≥0} r_e − Σ_{T∌e, r_e<0} r_e is a "profit by
consuming occurrences" account of a single decoded stream: a linear encoding
whose bound is complete once the connectivity has been resolved. On the *coded*
side (the tour must still be found as one cyclic structure) the representation
**cannot** separate the optima without a search. Measured (C-MG-001): 0 certified
non-optimal tours, but only 8 tight fields out of ~2400 sampled fields, each
certifying exactly the optimal tour(s) — the certificate is correct but rare, so
it cannot serve as a decoder. (An earlier draft of this item borrowed the
"resolved/coded" vocabulary of the one-shot-information literature; that
borrowing is withdrawn — the statement here is only about this representation.)

**(v) The route cannot say anything about search dynamics.** All objects here are
*static*: a tour's position in the M0 order, the LP value, reduced costs. Nothing
in the representation describes a trajectory (which M-D and M-F own), and the
experiments confirm no dynamics: the M0 order is a step function of k, the LP
value is a fixed number per instance. **Cannot** explain barrier heights,
attractor counts, or why a repair of k occurrences is "hard".

## Evidence

All limits are backed by the records named in Dependencies; the numbers above are
quoted from their Evidence sections and from the artifacts
`tsp/routes/mg_open/data/{gauge,lp,conj}.json`.

## Counterexamples

(none: this record makes only negative claims that are individually supported)

## Status

proof-sketch (2026-12-02): (i)–(iii) are proved statements' corollaries, (iv)–(v)
are consequences plus measured support.

## Dependencies

X-MG-001, L-MG2-001, T-MG2-001, C-MG-001, C-MG2-002, D-MG2-001.

## Implications

- The route's *usable* contribution is narrow and sharp: (a) the audit-field
  certificate (T-MG2-001 (4)–(5), C-MG-001) as a candidate/pruning rule derived
  **without** reference tours; (b) the negative result that 2-matching/spectral/
  squared-linear views cannot give exact oracles or cost-aware rankings.
- What survives as a *testable algorithmic* item: ALG-MG-001 (audit-field
  decoding) — not implemented in this block.

## Open Questions

- Does the audit field r from the LP add anything to 1-tree α-nearness as a
  candidate list at n ≤ 12? (Requires a correct DhK/1-tree instrument, which is
  the current blocker.)
- Is there *any* representation in this algebra whose energy order is
  cost-consistent for every metric? (L-MG2-001 (ii) says no for single covers; the
  multi-cover rank family is the only remaining hope.)

## Review Notes

(unreviewed)
