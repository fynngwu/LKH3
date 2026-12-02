# E4-PR-002 — Cost of geometric and rank filters, and the concentration/deficiency laws

- **Type:** Empirical Finding
- **Route:** PR
- **Owner:** route-pr (Round 4)
- **Date:** 2026-12-02
- **Status:** numerically-supported (exact enumeration)
- **Strength:** numerical
- **Provenance:** [ORIGINAL]
- **Review:** unreviewed
- **Dependencies:** [L4-PR-001](../lemmas/L4-PR-001-triangle-perimeter-bound.md)
  (turn deficit), [T4-PR-002](../theorems/T4-PR-002-turn-deficiency-bound.md)
  (deficiency identity), [E4-PR-001](E4-PR-001-opt-rank-law.md)

## Statement

Same 150 exact instances as E4-PR-001 (five point processes, n = 8..14, integer
coordinates, `round(EUCLID·1000)`, optimum by enumeration).

**F1 — filter cost, measured in optimal-tour mass** (`Σ f_e` over filtered-out
edges, divided by `Σ_e f_e = n·m = 1851`):

| filter (forbid an edge if …) | tour-edge mass killed | share | edges removed |
|---|---|---|---|
| `rank > 3` | 72 | **3.9 %** | 5,020 |
| *covered* (diameter disk contains a point) | 183 | **9.9 %** | 6,709 |
| `rank > 1` | 293 | 15.8 % | 7,036 |
| `rank > 0` | 744 | 40.2 % | 7,895 |

Per family, share of optimal-tour-edge mass killed by the covered filter:
uniform 8.5 %, grid 6.1 %, cluster 16.8 %, gaussian mixture 19.7 %, **regular
n-gon 0.0 %** (maximal super-set property, below).

**F2 — concentration `C` and turn deficiency `D` of the optimum** (means over
the instances; `C = max edge/(L*/n)`, `D = 2 − Σ_i |v_{i−1}v_{i+1}|/L*`):

| family | C | D |
|---|---|---|
| circle (n-gon) | 1.00 | 0.085 |
| grid (lattice) | 1.63–1.69 | 0.506 |
| uniform | 2.03–2.07 | 0.390 |
| gaussian mixture | 3.15–3.28 | 0.296 |
| 4-cluster | 3.50–3.68 | 0.109 |

**F3 — the deficiency identity** (T4-PR-002 §1) holds on **every** stored optimal
tour: 0 violations in 1,851 triples / 162 tours (`hyp.py --check`).

**F4 — the covered filter and concentration are related in the direction the
turn law predicts.** The two families with the highest `C` (cluster, mixture)
lose the most optimal mass to the covered filter (16.8 %, 19.7 %), the two
lowest-`C` families lose the least (uniform 8.5 %, grid 6.1 %), and the n-gon —
where every edge is a chord or a side and `C = 1` — loses nothing. Correlation of the
family means: **`r = 0.972`** between `C` and the covered-filter loss over the
5 families (n = 5, indicative only — not a law).

## Assumptions

Exact integer instances; the "covered" test is `(a−c)·(b−c) < 0` for some third
point `c` (Thales' obtuse-angle test), i.e. the open disk with diameter `ab`
contains `c`. Ties on the lattice: a lattice edge may touch the disk boundary
exactly (`dot = 0`), which counts as *not* covered — this is why the grid family
shows a residual 6.1 %.

## Motivation

Round-3/4 candidate literature uses empty-disk (`Delaunay`-type, "PIT") and
`k`-NN filters, trading candidate-set size for safety. This record measures the
trade at the only scale where safety is checkable exactly, and relates the cost
to a *tour-intrinsic* statistic (concentration), not to an instance label.

## Derivation

Definition-driven. Filter cost = `Σ_{e forbidden} f_e / (n m)`. Concentration
and deficiency are computed from the exact optimal tour coordinates.

## Evidence

`.venv/bin/python tsp/routes/r4_pr/laws.py` (F1–F2 tables),
`filters.py` (F1 in mass), `hyp.py --check` (F3);
data `tsp/routes/r4_pr/data/ensembles/*.json` (150 files).

## Counterexamples / retractions

- An earlier version of this record reported the covered filter as costing
  **100 % of the optimal mass** on every instance. That was an instrument bug
  (inverted sign in the diameter-disk test, `dot > 0` instead of `dot < 0`).
  Corrected numbers above; the script was fixed and the data regenerated. This
  is recorded because the "counterintuitive boolean was the broken tool".
- "Empty-disk filters are never optimal-edge filters at small n": refuted —
  covered edges carry 9.9 % of optimal mass, and on the lattice 6.1 %.
- "The rank filter is the dangerous one": refuted — `rank > 3` costs 3.9 %,
  the covered filter 9.9 %.

## Status

numerically-supported, exact.

## Implications

1. **The best small-n filter measured is `rank > 3`** (3.9 % of optimal mass
   against 14.3 % of edges) — but it is very unevenly safe: 11.5 % of cluster
   optimal mass, 0.3 % uniform. Any solver-side use must be instance-adaptive,
   which is exactly what the concentration statistic `C` measures.
2. **`D` (deficiency) is a cheap `O(n)` statistic that separates families more
   strongly than `C`**: 0.085 (n-gon) → 0.506 (grid), a factor 6, while `C`
   spans 1.0 → 3.7 (factor 3.7). `D` is a candidate family-feature for a
   parameter scheduler — but see T4-PR-002 §3: `D` is a tour functional, so it
   mixes the instance geometry with the tour.
3. The n-gon's 0 % covered-filter loss is a **super-set property, not a
   geometry win**: in convex position no point is ever inside the diameter disk
   of two others, so the filter forbids nothing (1430 "forbidden" candidate edges
   contain no optimal edges). Degenerate row, do not over-read.

## Open Questions

Is the `C` → covered-filter-loss relationship stable at n ≥ 15 under sampling?
Does a turn-aware filter (L4-PR-001 §1: forbid `i–j–k` when
`|v_i v_k| + δ > Λ`) dominate the covered filter at n ≥ 15?

## Review Notes

For V: the filter-mass convention; the retracted 100 % claim; the lattice
`dot = 0` tie convention.
