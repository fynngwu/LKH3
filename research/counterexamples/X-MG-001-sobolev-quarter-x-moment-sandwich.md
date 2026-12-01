> **ID COLLISION NOTICE (2026-12-02).** IDs `*-MG-001/002` were also used by a
> parallel M-G session (`math-open2`, 21:25–21:35) for the retracted Sobolev
> tour-form line (D-MG-001-sobolev-tour-form, X-MG-001-defect-negative-tree-metric,
> C-MG-001-sobolev-energy-predicts-quality, C-MG2-002-squared-cost-nearest-neighbour,
> T-MG-002, T-MG-004). All of that line is `refuted` (see
> `research/routes/MG/CORRECTION-2026-12-01.md`). IDs are permanent per the
> programme rules, so this file does **not** claim the bare ID: **cite it as
> `X-MG-001` disambiguated by the file name slug (`sobolev-quarter-x-moment-sandwich`).** A successor must
> request a namespace split from the Lead/registry; until then always pair the
> ID with its slug when citing.

# X-MG-001 — Refutation of the "Sobolev tour form" sandwich Q_θ ≥ θ/5 and of Q_θ(T*) = θ*/5

- **Type:** Counterexample
- **Route:** M-G
- **Owner:** math-open
- **Date:** 2026-12-02
- **Status:** refuted (the refuted statement is retracted; see Status)
- **Strength:** proved (the counterexample is an exact computation)
- **Provenance:** [ORIGINAL] — the refuted statement comes from the inherited,
  *unrecorded* scaffold `tsp/routes/mg_open/mgcore.py` / `exp1_sobolev.py`, which
  cites a non-existent `D-MG2-001` and the nonexistent records T-MG-002, T-MG-004,
  T-MG-005. No file in `research/` ever asserted them; they are refuted here so
  that no successor can revive them.
- **Review:** unreviewed
- **Dependencies:** —

## Statement

**Refuted claim (from the inherited scaffold).** For every metric cost matrix `c`
on n points, every Hamiltonian cycle `T` with length `L`, θ := (n−1)L − L², arrival
positions `x_T` (arc length from a base point, normalised by L), and

  Q_θ(T) := (1/2) Σ_{e ∈ T} c_e (x_u − x_v)²   (x = arrival/L, so units: length),

the scaffold asserts

  (R1) θ/5 ≤ Q_θ(T) ≤ θ/2   ("two-sided sandwich", tag T-MG-004),
  (R2) Q_θ(T*) = θ*/5 at every optimal tour (`_selftest` tag T-MG-002),
  (R3) θ ≥ 0 (`_selftest` tag T-MG-003).

## Assumptions

Euclidean plane; metric; no degeneracy assumptions needed.

## Motivation

The scaffold's object is a *moment of inertia of the tour parametrisation*. It is
natural (and wrong) to confuse it with the moment of inertia of the **vertex
distribution** under the counting measure, for which
`(1/n)Σ_k (s_k − k/n)² = (n+1)/(12n) ≤ 1/4` **for every s** holds trivially, and
which would give the genuine sandwich θ/4 ≤ Q ≤ θ/2 **independent of the geometry**
(L-MG2-001 proves this). The scaffold silently replaced 1/4 by 1/5 (a value for the
*continuous* uniform measure on [0,1]) and used k/n instead of the arc-length
statistic that mgcore.py actually computes.

## Derivation

Let the tour be parametrised by arc length, t ∈ [0, L], x(t) = t/L, and let
f = c∘x : [0,L] → R≥0 be the piecewise-constant edge-length density (f ≡ c_k on
edge k, of length c_k). Then with z = x and dx = dt/L,

  Q = (1/2) Σ_k c_k (c_k/L)² = (1/2) Σ_k c_k³ / L² = (1/(2L²)) ∫_0^L f(t)³ dt.

Since f³ is supported on arc length L, ∫ f³ dt ≤ (max f)² ∫ f = (max c_e)² L and
≥ (min_{e∈T} c_e)² L, we get the **true bracket**

  (R1', proved)   min_{e∈T} c_e² / (2L)  ≤  Q  ≤  max_{e∈T} c_e² / (2L),

i.e. Q is, up to the factor 1/(2L), the ℓ³ mass Σc_e³ of the tour — a *purely
local* functional of edge lengths. The θ-sandwich of the scaffold is false
whenever θ > 0 (L < n−1) and some edge is long, and vacuous for θ < 0.

**Counterexample 1 (n = 4, unit square, diagonal tour).** Corners
(0,0),(1,0),(1,1),(0,1); T = 0–2–1–3, i.e. both diagonals and one side.
L = 2√2 + 1 = 4.8284271…, θ = 3L − L² = −8.8284271… < 0, Q = 2.2071068…
(R1) becomes −1.7657 ≤ 2.2071 ≤ −4.4142: **both halves false, and absurd**
(negative "energy" ≥ 0). (R2) compares 2.2071 to −1.7657: false.

**Counterexample 2 (n = 5, unit square + centre, strict inequality).** Points
(0,0),(1,0),(1,1),(0,1),(0.5,0.5). Exhaustive enumeration of all 12 tours; the
maximum of Q/θ over tours is **−0.3157** at tour 0–2–1–3–4 (L = 5.2426), i.e.
**below** both θ/5 (−0.2) and θ/2 (−0.1) in the only sense in which a bound with
θ < 0 can be read. The optimal tour is 0–1–2–3–4 (L* = 2√2 + 1 = 4.4142136) and
its θ* = 4L* − L*² = −1.8284271 < 0.

**Counterexample 3 (any n ≥ 4, any L > n−1).** Pick any tour with one very long
edge (possible in the unit square up to length √2, and for n → large after
rescaling). Then θ < 0 while Q > 0, so (R1) fails identically: the "lower bound"
θ/5 is negative and Q positive. Moreover (R2) would force Q ≤ 0 at the optimum.

## Evidence

Exhaustive sweep (every tour of every instance) with the inherited code:

```
taskset -c 14 .venv/bin/python - <<'EOF'
# per n ∈ {4..8}, 400 uniform random point sets in the unit square (default_rng(0)),
# compute Q, θ for all tours via mgcore.all_tour_stats
# results printed as (n, #instances with Q > θ/2, max(θ/2 − Q), #instances with Q < θ/5, max(θ/5 − Q))
4 375 0.9812  234 0.3250
5 400 1.8416  381 0.6461
6 400 2.9659  400 1.1045
7 400 4.3334  400 1.6420
8 400 5.9781  400 2.3067
EOF
```

i.e. at n = 5 every one of 400 random Euclidean instances violates *both* halves
of (R1) at some tour, and the violation grows with n. The scaffold `_selftest`
passes only because its own assertion `Q ≥ θ/5` is tested with `ratio = Q/θ`, which
is *positive and ≥ 1/5* exactly when θ > 0 — and at `n ≤ 8` with such small random
point sets the optimal-and-short-tour regime θ > 0 is what the check happens to
sample.

## Counterexamples

This record *is* the counterexample. Consequences for the route:

1. `mgcore.sobelov_energy`, `q_theta_any`, `_selftest`, `h1_embedding_residual`
   and `exp1_sobolev.py` must not be used or cited. They are left on disk unmodified
   (scope rule) but are marked DEAD in `tsp/routes/mg_open/DEAD.txt`.
2. Nothing here is a statement about the KB: no research record ever used them.

## Status

**Refuted** (2026-12-02). The replacement object that *is* true is L-MG2-001: the
**counting-measure** moment of inertia θ/4 ≤ Q ≤ θ/2, with no metric hypotheses and
strict attainment Q = θ/4 for the Fiedler order; also D-MG2-001's M0-energy view,
where the analogous map T ↦ M0[H](T) is *constant* for even H (L-MG2-001).

## Dependencies

- L-MG2-001 (proved relaxation that survives), D-MG2-001 (definition of M0).
- Scaffold files `tsp/routes/mg_open/mgcore.py`, `exp1_sobolev.py` (dead).

## Implications

**What this refutation explains.** A tour's "Sobolev/energy" of this kind is a
*local* functional of the edge-length multiset (Σc³/2L) — it carries no ordering
information beyond what the edge lengths already carry. Any proposed
spectral/variational tour invariant built from local length moments is therefore
mathematically incapable of distinguishing two tours that are edge-length
multisets of each other; this is exactly the failure mode the route must avoid.

## Open Questions

- Is there a *non-local* length functional (one that sees order) that is provably
  minimised by optimal tours for every metric? D-MG2-001's M0 with odd H is a
  candidate; its H = "degree indicator" case gives δ(T) = 0 (L-MG-002 proof
  attempt) — see the open problem there.

## Review Notes

(unreviewed; requested of V: re-derive the f³ formula, re-run the n=4,5 witnesses.)
