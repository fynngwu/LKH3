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
- **Status:** proof-attempt ((iii)–(iv) corrected in Round 3; other sections historical and not revalidated)
- **Strength:** proof-sketch
- **Provenance:** [REDISCOVERED] corrected LP interpretation is classical; no novelty claim.
- **Review:** unreviewed
- **Dependencies:** for (iii)–(iv), [T-MG2-002](../theorems/T-MG2-002-degree-two-models-and-duals.md), [T-MG2-003](../theorems/T-MG2-003-optimal-face-recovery.md), [X-MG2-001](../counterexamples/X-MG2-001-degree-two-separation-witnesses.md).

Round 3 scope: only the LP portion is maintained here. In particular, the old overlap count in (ii) is not usable (distinct tours cannot share exactly `n−1` edges), and squaring an affine function of overlap need not preserve its distinct values. See the [Round 3 handoff](../routes/MG/HANDOFF.md#round-3-handoff).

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

**(iii) Degree-two relaxations can have three distinct obstructions.** In T-MG2-002, `U≤C≤I≤TSP` and `C≤S≤TSP` are separate statements. Capacities eliminate doubled edges, binary restrictions eliminate genuine fractional vertices, and SEC impose cut constraints but do not force a binary tour. X-MG2-001 exhibits each obstruction separately. Merely recognizing that each tour fits the degree equations changes none of these relaxation values.

**(iv) The audit field is an exact lower-bound certificate, not a decoder.** The capped gap is `Σ_{e∈T,r_e>0} r_e − Σ_{e∉T,r_e<0} r_e` for a tour `T`. At equality the negative edges must be present and the positive ones absent. If the bound is tight, exactly all optimum tours attain it by definition; if the capped LP is strictly below TSP, no such field can be tight. T-MG2-003 recovers exact LP fixings from the face but still permits an open Hamiltonicity gap. No rate of tightness or assertion about search difficulty follows from the old field samples.

**(v) The route cannot say anything about search dynamics.** All objects here are
*static*: a tour's position in the M0 order, the LP value, reduced costs. Nothing
in the representation describes a trajectory (which M-D and M-F own), and the
experiments confirm no dynamics: the M0 order is a step function of k, the LP
value is a fixed number per instance. **Cannot** explain barrier heights,
attractor counts, or why a repair of k occurrences is "hard".

## Evidence

For (iii)–(iv), reproducible exact witnesses through `n=10` are in [X-MG2-001](../counterexamples/X-MG2-001-degree-two-separation-witnesses.md). Historical M0 and uncapped floating summaries were not rerun or used for Round 3.

## Counterexamples

[X-MG2-001](../counterexamples/X-MG2-001-degree-two-separation-witnesses.md) separates the LP variants and shows why connectivity of the exact SEC allowed graph does not guarantee a tour at that bound.

## Status

2026-12-02: proof-attempt. The corrected LP implications follow from the linked replacements pending V. The other sections remain historical, not endorsements of the predecessor's broad conclusions.

## Dependencies

For (iii)–(iv), T-MG2-002 defines the objects and proves the dual formulas; T-MG2-003 addresses recovery and its limits; X-MG2-001 supplies the explicit separations.

## Implications

The LP face is useful as a certificate **at its bound**. Its signs alone are not a universal TSP pruning rule at an open gap. No decoder or evaluated algorithm is claimed.

## Open Questions

Check the exact face recovery with V and then check coordinate fixings from a fresh capped LP solve on the bridge fixture. Revisit the M0 statements only after a separate audit of the overlap formulas and counts.

## Review Notes

Unreviewed.

## Correction history

- **2026-12-02 (Round 3).** “the whole gap is *integrality*” conflated edge capacities, fractional vertices, and subtours. “and equal to OPT in 14/700 (2 %)” is not supported by the archived [instrument and predicate](../conjectures/C-MG2-002-integral-lp-is-a-tour.md), and says nothing about capped LP tightness.
- “the certificate is correct but rare, so it cannot serve as a decoder” relied on unvalidated field counts; it is replaced by exact attainment conditions and a counterexample to sufficiency of connected support, not a frequency or runtime claim.
- **Replacement for (iii)–(iv):** [T-MG2-002](../theorems/T-MG2-002-degree-two-models-and-duals.md), [T-MG2-003](../theorems/T-MG2-003-optimal-face-recovery.md).
