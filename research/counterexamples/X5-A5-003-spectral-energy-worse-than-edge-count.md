# X5-A5-003 — The graph-Dirichlet energy `xᵀLx` of the symmetric difference is a *worse* predictor of the repair cost than plain edge count

- **Type:** Counterexample (to the spectral formalisation earning its keep)
- **Route:** A5 (Round 5)
- **Owner:** a5
- **Date:** 2026-12-03
- **Status:** refuted (the spectral quantity carries no predictive value beyond edge count; it carries less)
- **Strength:** numerical
- **Provenance:** [ORIGINAL]
- **Review:** unreviewed
- **Dependencies:** E5-A5-001, BRIEF item 3

## Statement

BRIEF item 3 asks: build the geometric graph, form
`x = 1_T − 1_{T*}`, and test whether the energy `xᵀLx` predicts the scale of the
needed repair better than edge count.  It does not.

Measured over **all** tours `T ≠ T*` on 10 clustered instances (no sampling):

| instance | n | r(E, δ) | r(edges, δ) | ρ(E, δ) | ρ(edges, δ) |
|---|---|---|---|---|---|
| c3x2_e1   | 6 | +0.083 | **+0.502** | −0.027 | **+0.543** |
| c2x3_e1   | 6 | +0.317 | **+0.430** | +0.253 | **+0.679** |
| c3x2_l1   | 6 | +0.132 | **+0.530** | +0.113 | **+0.607** |
| c4x2_e1   | 8 | −0.020 | **+0.634** | −0.017 | **+0.627** |
| c4x2_l1   | 8 | −0.584 | **+0.618** | −0.679 | **+0.620** |
| c3x3_e1   | 9 | −0.027 | **+0.514** | −0.019 | **+0.517** |
| c3x3_l1   | 9 | −0.074 | **+0.600** | −0.072 | **+0.584** |
| c3x3_e2   | 9 | +0.066 | **+0.479** | +0.041 | **+0.541** |
| c2x5_e1   | 10 | −0.111 | **+0.404** | −0.114 | **+0.517** |
| c3x3_2_l1 | 10 | −0.098 | **+0.455** | −0.097 | **+0.488** |
| **mean \|r\|** | | **0.151** | **0.517** | | |

Edge count explains roughly a quarter of the cost variance and has the *correct
sign* in 10/10 instances.  The energy has ~2% of the variance, the wrong sign in
7/10, and in the one instance where it is large (`c4x2_l1`, r = −0.584) it is
large with the **wrong sign**: high graph-energy differences correspond to
*cheap* repairs.

## Definitions used (stated as the BRIEF requires)

- **Graph:** 3-nearest-neighbour graph on the vertices, built from the distance
  matrix itself (no coordinates), symmetrised, unweighted.
- **Vector:** `x(v) = #{T-edges at v} − #{T*-edges at v} ∈ {−2,…,2}`.
- **Inner product / form:** `E = xᵀLx = Σ_{{u,v}∈G} (x(u) − x(v))²`, the standard
  graph-Dirichlet (Sobolev H¹) energy.
- **Target:** `δ(T) = c(T) − c(T*)` and, separately, the scale of the needed
  repair; the table uses `δ` because the census (`E5-A5-001`) shows the repair
  scale *is* determined by the fine/3-opt component at these sizes.

## Why it fails (mechanism)

`xᵀLx` rewards *low-frequency* differences, i.e. differences concentrated in
one region of the graph.  But at a 2-opt optimum the difference to the optimum is
typically a handful of alternating cycles spread over the clusters
(cf. E4-RE-002): it is high-frequency by construction.  A quantity that scores
spread-out differences as cheap actively mis-ranks exactly the repairs that are
expensive.  The related programme record `C-MG-001` (Sobolev energy predicts
quality) is a *different* object (energy of the tour indicator, not of the
difference to the optimum) and is not contradicted here.

## Status

Refuted as a predictor in this family.  Recorded as the Q3 spectral answer:
the spectral formalisation does not earn its keep, and this is the negative
result the BRIEF anticipates as legitimate.

## Evidence

Command::

    .venv/bin/python -m tsp.routes.r5_a5.spectral

writes `tsp/routes/r5_a5/data/spectral.json`.

## Implications

Do not spend Round-6 effort on spectral measures of the tour-difference vector.
If a spectral handle is wanted, the object to try is the **spectrum of the
alternating-cycle decomposition** (number and length of cycles in `T Δ T*`),
which is the decomposition E4-RE-002 actually found, not a Laplacian energy of
the vertex-incidence difference.

## Open Questions

Does the *cycle-length profile* of `T Δ T*` (a genuinely multi-scale invariant:
one long cycle vs several short ones) predict the repair cost better than edge
count?  That is the one spectral-adjacent test still worth running, and it is
the direct successor to this record.
