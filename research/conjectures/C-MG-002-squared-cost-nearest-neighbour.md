> **ID COLLISION (2026-12-02).** `C-MG2-002` is also used by the *current* M-G block
> ("A": certification / integrality). This file is the *old* Sobolev line ("B").

# C-MG2-002 — Nearest-neighbour in the Q-norm equals nearest-neighbour in the metric

> **RETRACTED 2026-12-01 21:35.** The self-test that this record relied on
> **fails**; the arc-length lift is ill-posed (see
> `research/routes/MG/CORRECTION-2026-12-01.md`). Status changed to
> `refuted`; do not build on this record.

- **Type:** Conjecture
- **Route:** M-G
- **Owner:** math-open2
- **Date:** 2026-12-01
- **Status:** refuted
- **Strength:** speculative
- **Provenance:** [ORIGINAL]
- **Review:** unreviewed
- **Dependencies:** D-MG2-001

## Statement

Fix a Euclidean point set and a square-rescaled metric `c` (so `c_uv` in
`[delta, D]` with `c_uv^2` in a geometric range). Let

    T_Q := argmin { sum_{e in T} c_e^2 : T a tour }   (the tour whose incidence
           vector has minimal norm in the VECTOR space R^{E} with the
           *Euclidean* inner product, i.e. the "geometric/spectral" object of the
           route: the optimal tour of the cost matrix `c.^2`),

    T_L := argmin { sum_{e in T} c_e : T a tour }     (the TSP optimum),

    T_GEO := nearest-neighbour tour.

Observed (hand check, to be machine-verified): `T_Q = T_GEO` on essentially all
instances of the planned experiment, and both differ from `T_L`.

**Conjecture:** for uniformly random point sets in the unit square,

  (a) `P(T_Q = T_GEO) >= 0.6` for `n = 8` (TSPLIB-like geometry), and
  (b) `P(T_Q = T_L) -> 0` exponentially, i.e. minimising the *squared* length
      is a strictly different optimisation problem that does not approximate
      the TSP, and
  (c) the ratio `c(T_Q) / c(T_L)` grows like `Theta(sqrt n)` (squared-cost
      minimisation favours many short edges and "fat" structure).

Part (a) is the surprising one and the one the experiment must settle: it is a
statement about the geometry of square-embedded metrics.

## Assumptions

Euclidean unit square; solutions enumerated exactly for `n <= 10` (Held–Karp
for `T_L`, the same DP with the cost matrix `c.^2` for `T_Q`, ties broken
distinctly).

## Motivation

`Q_theta` is a *linear* functional of the squared distances only in the
degenerate case where the arrival map is fixed; the natural relaxed object is
"squared-distance TSP", whose optimum is the `Q`-minimal tour. If that tour is
the greedy tour, the route has a *sharp* explanation of why the Q-view is
weak: squared cost is a geometric girth problem, not a routing problem.

## Derivation

Squared Euclidean distance is conditionally negative definite (BHH/Steele
viewpoint); `c.^2` is the cost matrix of the "potential"-like relaxation. For
*random uniform points*, minimising `sum c_e^2` over tours is close to
minimising the sum of squared nearest-neighbour distances — the greedy tour has
that property. The precise inequality motivating the conjecture:
`sum_{e in T} c_e^2 >= sum_{v} d(v, NN(v))^2` with equality only when the
nearest-neighbour relation is 2-factor-like.

## Evidence

**None yet** (experiment `exp2_squared.py` planned, not written). Hand check on
a 5-point example is required before the conjecture is recorded as tested.

## Counterexamples

To be searched by the experiment: a point set where `T_Q != T_GEO`.

## Status

conjecture, numerically untested, 2026-12-01.

## Dependencies

D-MG2-001. X-MG-001 (only Euclidean metrics here).

## Implications

If true, it is the route's cleanest "fails to explain" result: the
squared-distance (spectral/embedding) view optimises a *different* combinatorial
problem; the Q-energy is not a surrogate for length.

## Open Questions

1. Same question with `c.^p` for `p` interpolating from 1 to 2 — is there a
   critical `p*` beyond which the optimum switches to the greedy tour?
2. Does the statement survive for clustered point sets (the k-opt failure
   structure of EXT1-02 looks like a two-cluster obstruction)?

## Review Notes

(unreviewed.)
