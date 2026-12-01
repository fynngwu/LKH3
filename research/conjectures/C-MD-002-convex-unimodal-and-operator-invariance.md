# C-MD-002 — Convex position admits a single 2-opt attractor, and K is operator-invariant

- **Type:** Conjecture
- **Route:** M-D
- **Owner:** route-md
- **Date:** 2026-12-02
- **Status:** numerically-supported (exact for `n <= 10`, no proof)
- **Strength:** numerical
- **Provenance:** [ORIGINAL] the convex-position statement as posed here.
  [REDISCOVERED] the underlying fact — that on points in convex position the 2-opt
  local optima coincide with the optimum — is related to the classical
  uncrossing/crossing-free argument (Croes 1958; Flood 1956 — classical, source to
  locate), which shows the *optimal* tour of a convex-position instance is the
  boundary 2-opt attractor.
- **Review:** unreviewed
- **Dependencies:** D-MD-001, D-MD-002, E-MD-001 (F2, F4)

## Statement

**Part A (convex unimodality).** Let the `n` points of a Euclidean TSP instance be in
**convex position** (all on the boundary of their convex hull). Then the 2-opt descent
landscape on `X_n` (D-MD-002) is unimodal:

```
K = 1 and the unique attractor is the optimal tour.
```

**Part B (operator invariance).** For **any** symmetric-cost instance, the
best-improvement and first-improvement descent maps have **identical fixed-point
sets**: a tour is a best-improvement fixed point iff it is a first-improvement fixed
point. Consequently `K` and the set of attractors are operator-invariant; only basin
*masses* depend on the operator.

## Assumptions

Euclidean costs, unit-scale coordinates; full 2-opt neighbourhood (D-MD-001);
`TIE_EPS = 1e-12`. Part A is stated for points in convex position including the
degenerate regular-polygon case (exact ties), for which "the optimal tour" means the
boundary cycle and `optimal_basin_mass = 1`. Part B needs only `B(S)=S iff F(S)=S`,
i.e. there is no strictly improving neighbour, which is symmetric cost and nothing else.

## Motivation

Part A identifies a **complete geometric characterisation-free class** where the
2-opt landscape carries no meta-structure at all, which is useful as a negative
control: any landscape statistic that reports "multi-basin structure" on a
convex-position instance is measuring noise. Part B is the reason `K` is a safe
statistic to report once (rather than per operator) and explains why the operator
choice in E-MD-001 changes basin masses but never `K`.

## Derivation

**Part B is elementary.** `B(S) = S` iff no neighbour has strictly lower cost (ties are
not improvements); `F(S) = S` iff no neighbour has strictly lower cost. The two
predicates are the same. Hence the fixed-point sets coincide exactly. (The
implementation asserts this indirectly: `descent_stats.csv` reports identical
`K_attractors` in the `best` and `first` row of every instance.)

**Part A: what is proved and what is not.** If all points are in convex position, a
tour with crossing edges is 2-opt improvable (the classical uncrossing step), and the
boundary cycle has no crossing. Hence every 2-opt local optimum must be crossing-free;
for points in convex position there is exactly one crossing-free Hamiltonian cycle, the
boundary. So *every* 2-opt attractor is the boundary cycle and `K = 1`. This argument
is complete **provided** the uncrossing step is a legal 2-opt move — which is true in
the strict (non-degenerate) case. In the degenerate regular-polygon case exact ties
appear and the uncrossing step may be cost-neutral rather than strictly improving,
which is why the statement is recorded as numerically supported rather than proved: the
`TIE_EPS` convention decides it. The exhaustive check covers exactly that gap for
`n <= 10`.

## Evidence

**Exhaustive.** `circle` (regular polygon) and `circle_jitter` (convex position with
`0.02`-relative radial jitter) at `n = 6..10`, both operators: `K = 1`,
`optimal_basin_mass = 1.000`, `n_opt_attractors = 1` in every one of the 20 instance
cells (`data/descent_stats.csv`). The `circle` family has exact cost ties, so the
`TIE_EPS` path is exercised.

**Part B, exhaustive.** In all 60 instance cells at `n <= 9` (and the `n = 10` cells),
`K_attractors` is identical between the `best` and `first` rows of the same instance —
no exception in 240 rows of `data/descent_stats.csv`. Basin masses differ
substantially (e.g. `clustered_n8_s0`: optimal-basin mass 0.750 best vs 0.555 first),
so agreement on `K` is not an artifact of identical basins.

**Reproduction.**

```
taskset -c 11 .venv/bin/python tsp/routes/md_dyn/descent.py --n 6,7,8,9,10
taskset -c 11 .venv/bin/python tsp/routes/md_dyn/aggregate.py
```

Artifacts: `data/descent_stats.csv` (`K_attractors`, `optimal_basin_mass`,
`n_opt_attractors`), `data/agg_descent.csv`, `data/SUMMARY.md`.

## Counterexamples

Counterexample search run and **failed**: no convex-position instance at `n <= 10` with
`K > 1`; no instance at all with `K_best != K_first`. The nearest non-trivial situation
is `circle_jitter`, where the jitter is small enough to keep convex position; it also
gives `K = 1`, supporting the claim that convexity (not symmetry) is the operative
condition.

## Status

Conjecture; Part B is an elementary theorem (statement above) and is recorded here for
completeness — it may be promoted to `L-MD-*` by a reviewer after an independent check.
Part A is numerically supported and exact for `n <= 10`; 2026-12-02.

## Dependencies

D-MD-001, D-MD-002; evidence E-MD-001 (F2, F4). External: 2-opt uncrossing
(classical, source to locate).

## Implications

* **Negative control:** convex-position instances must never be used to demonstrate
  multi-basin or funnel structure on a 2-opt landscape.
* **Reporting convention:** since `K` is operator-invariant (Part B), suite-level
  reporting of `K` needs one number per instance, and operator comparisons must be made
  on basin *mass*, not on `K`.
* If Part A fails for some `n`, the failure must come from the degenerate-tie path,
  which is a concrete target for a counterexample hunt (a convex-position instance with
  a non-boundary 2-opt local optimum).

## Open Questions

* **Part B promotion:** is the equality of fixed-point sets already in the literature
  as a remark? If so, mark `[REDISCOVERED]` and promote to a lemma with the one-line
  proof.
* **Part A at larger n:** exhaustive check at `n = 11, 12` for `circle`/`circle_jitter`.
* Is the converse true: `K = 1` for a point set **not** in convex position implies
  nothing about convexity? (Yes trivially — uniform instances with `K = 1` are
  non-convex, so no converse. Recorded to prevent a misreading.)

## Review Notes

*(awaiting V review)*
