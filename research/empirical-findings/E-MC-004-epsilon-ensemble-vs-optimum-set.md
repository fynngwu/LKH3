# E-MC-004 — Do ε-near-optimal ensembles behave like (A) or like (B)? The single-optimum bias, quantified

- **Type:** Empirical Finding
- **Route:** M-C
- **Owner:** struct-stats (route-mc)
- **Date:** 2026-12-02
- **Status:** numerically-supported — exact enumeration of NO(I, ε) at n ≤ 12
- **Strength:** exact (small n), numerical (interpretation)
- **Provenance:** [ORIGINAL] measurement
- **Review:** addresses EXT1-04 ("how local decisions affect global optimality";
  single-optimum claims demoted)
- **Dependencies:** D-MC-001 ((A)/(B)/(C)/(D)); E-MC-003 (the exact (A)
  baseline); E-MC-002 (the (B)/(D) side)

## Question

D-MC-001 defines (A) = Uniform(OPT(I)) and warns that a near-optimal
ensemble (LKH runs at a budget) is a (B)/(D) object. The question this record
settles at enumerable n: **how far off is an ε-band ensemble from (A), and in
which direction?**

## Design

For every instance of E-MC-003's grid (7 families × n = 6..12 × 3 seeds) and
ε ∈ {⌈1 % L*⌉, ⌈2 % L*⌉} we enumerate NO(I, ε) **exactly** and compute:

- `m_ε` = |NO(I, ε)|;
- **P0(ε)** = (edge-occurrences of the band that lie on an edge absent from
  every optimal tour) / (n · m_ε). This is the fraction of the ε-ensemble's
  mass sitting on edges with p_e = 0. P0(0) = 0 by construction;
- Δ(ε) = H_marg − ln m_ε (entropy gap vs the *band*).

## Result 1 — P0 at ε = 1 % / 2 %, by family (median over rows, range)

| family | m_ε (median) | P0(1 %) | P0(2 %) |
|---|---|---|---|
| uniform | 1 | 0.00 % [0, 27.5] | 11.1 % [0, 33.0] |
| jittered grid | 1–3 | 0.00 % | 0–17 % |
| clustered | **23** | **29.2 % [2.3, 47.2]** | **39.2 % [19.2, 52.0]** |
| grid (3×3) | 8 | 0.00 % | 0.00 % |
| convex | 1 | 0.00 % | 0.00 % |
| circle | 1 | 0.00 % | 0.00 % |
| att532 lattice | 64 | 0.00 % | 0.00 % |

**Clustered instances are the decisive case.** There, a 1 % relax-and-reexact
band contains ~30 % (up to 47 %) of its edge-occurrences on edges that **no**
optimal tour uses; at 2 % it is ~40 % (up to 52 %). On the tie-rich grids and
lattices the 1 % band is *exactly* OPT(I) (m_ε = m_0, P0 = 0), so no
ε-relaxation tells (A) apart from a slightly larger ε there.

## Result 2 — Which limit does the ε-ensemble approach?

Three regimes, established by the numbers above:

1. **ε → 0 limit = (A) exactly.** At ε = 0 the ensemble *is* OPT(I) and P0 = 0.
   So the family {NO(I, ε)} interpolates between (A) at ε = 0 and a much larger
   set as ε grows.
2. **Small ε on tie-rich geometry = still (A)-like.** grid/att532 at 1 % (and
   even 2 %): the band does not grow (m_ε = m_0), P0 = 0. The ε-ensemble behaves
   *like (A)* here because it *is* (A).
3. **Small ε on clustered geometry = (B)-like immediately.** At 1 % the band
   already has ~50× more tours than OPT and a third of its edges have p_e = 0.
   A sampler from NO(I, ε) that is not uniform on OPT(I) — and any real solver
   is not — will report 0.3–0.5 of its edges as "frequent" when their (A)-mass
   is exactly 0.

So: **the ε-ensemble behaves like (A) only where it coincides with (A); the
moment it grows, on clustered data, it acquires (B)'s characteristic failure —
mass on p_e = 0 edges — within the first 1 % of cost.** Uniform/convex/circle
at n ≤ 12 need 2 % before the same happens (P0 up to 33 %), because their band
grows late (m_ε = 1 up to 1 %).

## Result 3 — The single-optimum bias is exactly P0-type, and it does not
   vanish with more runs

For the LKH ensembles of E-MC-002:

- **consensus regime** (u1k, c1k, 10/10 identical): the empirical measure (D) is
  a point mass, i.e. (B) ≈ (C) = δ_{T0}. Its P0-analogue is
  "(n − |edges shared with OPT|)/n", which is 0 only if T0 is optimal;
- **u5k (θ = 90 s)**: mean pairwise symdiff 273/5000, cost spread 0.037 % —
  already ≥ the 1 % band we measured, so the ε-experiment's clustered case is
  the relevant one, and it says: **expect ~30 % of near-optimal-ensemble edges
  in no optimal tour**;
- **eil101** (all runs optimal, tours differ): here (B) ⊆ OPT(I) and P0 = 0 —
  the ε-ensemble and (A) agree in support; the difference is only in the
  weights among OPT(I), which E-MC-005 addresses.

**Consequence for the single-optimum claim**: the bias of using one reference
optimum (C) instead of (A) is *not* reduced by running the solver more times;
it is reduced only by having p_e ≈ 0 edges correctly excluded — and an
ensemble that is 0.04 % off OPT (u5k) can already contain them.

## Assumptions / metric

Integer-rounded Euclidean distances (as E-MC-003); tie structure is therefore
partly engineered (grid/lattice). ε is relative to L* of the rounded matrix.
n ≤ 12, exhaustive. Nothing here is a claim at n ≥ 1000; see *Scope warning*.

## Evidence

- `research/routes/MC/artifacts/E3-*.json`: per-row `stats[eps]` with
  `band_edge_p0_fraction`, `m`, `entropy_gap`, `n_band_edges_in_no_opt_tour`.
- Code: `tsp/analysis/struct/mc_ensemble.py` (`analyze`, `run_grid`).
- Reproduce:
  `taskset -c 10 .venv/bin/python tsp/analysis/struct/mc_ensemble.py --families clustered --n 6 12 --seeds 3 --eps-rel 0.01 0.02 --json OUT.json`

## Counterexamples

- "An ensemble that is within 1 % of OPT is a good proxy for the optimum set"
  — refuted on clustered instances (P0 ≈ 30 %). It is a **good cost proxy** and
  a **bad set proxy**; the two must not be conflated.
- "More runs fix the single-optimum bias" — refuted: at u1k 10/10 identical the
  (D) limit *is* (C).

## Status

numerically-supported, exact small-n, 2026-12-02.

## Scope warning (what does NOT transfer)

P0 values are computed with a *uniform* law on NO(I, ε). A real solver's law on
NO(I, ε) is not uniform, so the numbers above bound the *support* disagreement
(which edges have (A)-mass 0 but band-mass > 0), not the solver's own
probabilities. Transfer to n ≥ 1000 requires assuming (i) the solver's output
lies in NO(I, ε) for the measured relative ε, and (ii) a model for its
weighting — neither is established here.

## Dependencies

D-MC-001; E-MC-003 (exact (A) rows); E-MC-002 ((B)/(D) ensembles).

## Implications

- Edge-confidence / candidate-set filters built on near-optimal ensembles must
  exclude p_e = 0 edges by an (A)-level argument (exact at small n, geometric or
  dual in general), not by frequency in an ensemble: at 1 % on clustered data,
  a third of ensemble mass sits on such edges.
- For recombination: pooling ε-bands adds tours, but 30 % of the new edges are
  wrong in the (A) sense — a reason elite pools diverge in support, not only in
  weight.

## Open Questions

1. Is there an instance-family law P0(ε) ≈ a(family)·ε^b at fixed n, with b
   smaller on uniform and larger on clustered geometry?
2. Does the transition ε*(n) (where P0 > 0 first) scale like the minimum
   difference between edge-swap costs, i.e. exponentially small in n?
3. Can an (A)-level filter (M-B Delaunay/Gabriel-type, M-E α-nearness) be shown
   to exclude exactly the P0 edges on clustered instances without enumerating?

## Review Notes

(vacant — for V)
