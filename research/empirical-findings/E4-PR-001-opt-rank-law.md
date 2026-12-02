# E4-PR-001 — P(edge in an optimal tour | rank), exact, five point processes

- **Type:** Empirical Finding
- **Route:** PR
- **Owner:** route-pr (Round 4)
- **Date:** 2026-12-02
- **Status:** numerically-supported (exact enumeration, no sampling)
- **Strength:** numerical (exact counts, Wilson CIs)
- **Provenance:** [ORIGINAL] measurement; definition of rank follows D-MC-001's
  `minrank` (E-MC-001 for near-optimal tours)
- **Review:** unreviewed
- **Dependencies:** D-MC-001 (measure (A)); [E-MC-001](E-MC-001-edge-rank-law.md)
  (near-optimal analogue); instrument `tsp/routes/r4_pr/`

## Statement

150 instances, five point processes (uniform, 4-cluster σ=0.03, perfect lattice,
3–6-component Gaussian mixture, regular n-gon), n ∈ {8, 10, 11, 12, 13, 14},
5 seeds each, integer coordinates on 1000×1000, distances
`round(EUCLID×1000)`. Exact optimal-tour sets by complete enumeration
(139 of 150 instances have a unique optimum; 10 have 2; 1 has 3).

Pooled over n ≥ 10 (all processes):

| rank r | P(edge in opt \| rank = r) | 95 % Wilson CI | edges |
|---|---|---|---|
| 0 | **0.873** | [0.851, 0.892] | 1039 |
| 1 | 0.499 | [0.463, 0.534] | 750 |
| 2 | 0.140 | [0.119, 0.163] | 939 |
| 3 | 0.082 | [0.066, 0.103] | 850 |
| 4 | 0.026 | [0.018, 0.039] | 920 |
| 5 | 0.024 | [0.015, 0.037] | 794 |
| 6 | 0.019 | [0.012, 0.030] | 853 |
| 7 | 0.006 | [0.002, 0.016] | 628 |

Per family, restricted to the edges of the optimal tour:

| family | rank ≤ 0 | rank ≤ 1 | rank > 3 | concentration C |
|---|---|---|---|---|
| uniform | 0.560 | 0.876 | 0.000 | 2.07 |
| cluster | 0.604 | 0.713 | 0.124 | 3.68 |
| grid | 0.568 | 0.831 | 0.006 | 1.69 |
| gmm | 0.565 | 0.736 | 0.095 | 3.28 |
| circle | 0.658 | 1.000 | 0.000 | 1.00 |

`C = max edge / (L/n)` of the optimum. **The rank-0 share of an optimal tour is
0.553–0.658 in every family and every n** — the same band as E-MC-001's
0.564–0.591 for *near-optimal* LKH tours on n = 101…5000. This is the
reproduction of E-MC-001's minrank law on exact, (A)-level data.

## Assumptions, and what the law is NOT

- Every instance with m = 1: `p_e ∈ {0,1}`, so "P(edge in opt)" is an average
  over *instances*, not over tours. §1 of the report's P1 prediction held:
  generic point processes give a unique optimum, so the (A)-law is trivial per
  instance and the rank table above is a *cross-instance* statistic.
- M = 1 lattice-like cases (grid, n = 9k) give real (A)-laws (m = 2, 3): not
  treated separately because only 11 instances have m > 1.
- `rank` is ID-residual-free but ties are broken by vertex id (`argsort` stable
  on the integer matrix). On the lattice family grid instances with equal
  distances this tie-break is arbitrary but fixed; the grid rows of the table
  are therefore the family most sensitive to the tie convention.

## Motivation

E-MC-001 measured the rank law on LKH near-optimal tours (law (B)/(D)). This
record asks whether the same numbers describe the true optimal set (law (A)) at
n ≤ 14, which is the only n at which it is computable.

## Derivation

Definition-driven. `rank(a,b) = min(rank_a(b), rank_b(a))`,
`rank_u(v) = #{w ≠ u : d(u,w) < d(u,v)}` plus tie-break. No model fitted.

## Evidence

- Instrument `tsp/routes/r4_pr/hkdp.c` + `inst.enumerate_band`: **validated**
  against brute-force enumeration of all tours (`bad 0 of 180`, n = 5..8,
  ε ∈ {0,1,2}) and against `tsp/analysis/struct/enumtours.c` (`bad 0 of 90`,
  n = 8, 10, 12). See `validate.py`.
- Data `tsp/routes/r4_pr/data/ensembles/*.json` (150 files).
- Table: `.venv/bin/python tsp/routes/r4_pr/laws.py`.

## Counterexamples

The rank-0 share is **not** process-independent as a tour-level fraction: it is
0.658 on the circle (all tour edges are rank 1 in one orientation and 0 in the
other; every chord is rank > 1 or infinite) and 0.560 on uniform. Any claim of
the form "≥ 58 % of optimal-tour edges are nearest-neighbour edges, uniformly in
the family" is refuted by the cluster family in the other direction: its 5-NN
candidate set misses **12.4 %** of optimal-tour edges, versus 0.0 % uniform and
0.6 % grid.

## Status

numerically-supported, exact enumeration; scope n ≤ 14, integer coordinates,
nearest-integer distances.

## Implications

- A `k`-NN candidate filter with k = 5 loses 12 % of optimal-tour edges on
  clustered clouds at n ≤ 14 — consistent with (and an exact-n reproduction of)
  E-MC-001's near-optimal finding, which was its stated open question 2.
- P(rank ≤ 1) separates the processes sharply (1.000 circle, 0.876 uniform,
  0.713 cluster): *cluster structure, not n, is what makes a candidate set
  lossy*.
- The law is a cross-instance average; it does not license "edge e is optimal
  with probability 0.873" inside one instance (m = 1 ⇒ 0 or 1).

## Open Questions

Does the rank-0 share stay in the same band for *all* n, or drift? (needs
sampling from (A) at n ≥ 15 — not available). Ordered-pair (directed) rank law?

## Review Notes

For V: the tie convention and the circle family (where `rank ≤ 1` = 1.000 by
construction — a degenerate row, do not over-read it).
