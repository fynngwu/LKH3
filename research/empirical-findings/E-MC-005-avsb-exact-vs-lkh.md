# E-MC-005 — (A) vs (B) at n ≤ 12: exact optimum set against the LKH-induced law on the same integer matrices

- **Type:** Empirical Finding
- **Route:** M-C
- **Owner:** struct-stats (route-mc)
- **Date:** 2026-12-02
- **Status:** numerically-supported — (A) exact, (B)/(D) measured with LKH-3.
  **2026-12-02: the att532 rows and the "96 %" headline are VOID** — that family
  was collinear (generator bug). See E-MC-007 for the corrected measurement and
  the surviving conclusion.
- **Strength:** exact (A) + numerical (B), 36 rows
- **Provenance:** [ORIGINAL] measurement
- **Review:** addresses EXT1-04 core requirement ("(A) vs (B) at small n; which
  optima are missed")
- **Dependencies:** D-MC-001 (§1 (A), §2 (B)); E-MC-003 (exact (A) rows);
  E-MC-002 ((B)/(D) at large n); X-MC-001 (edge filters)

## Design

For 12 instances (families uniform, clustered, grid, att532-like lattice ×
n ∈ {6, 8, 10, 12} × 3 instance seeds; 36 rows):

- **(A):** exact enumeration of OPT(I) on the integer distance matrix
  (`mc_ensemble.enumerate_band`, Held–Karp-cored exhaustive DFS, no truncation).
- **(B)/(D):** S = 20 independent LKH-3 runs, **one process per seed**
  (`SEED = 1..20`), same EXPLICIT FULL_MATRIX, `MAX_CANDIDATES = 10`,
  `TIME_LIMIT = 3 s`, `TRACE_LEVEL = 0`. LKH's `RUNS=k` was *not* used because
  it keeps only the best of k trials — that is not k independent draws of (B).
- Both laws are evaluated on the same edge set (all n(n−1)/2 pairs).

Quantities: number of exact optima hit/missed, mean/max |q_e − p_e|,
edges with q_e > 0 but p_e = 0 (P0-type error: edges in **no** optimal tour that
the solver nevertheless returns), edges with p_e > 0 but q_e = 0 (missed (A)
support), and whether every returned tour is optimal (B ⊆ OPT(I)).

## Result

> **RETRACTION (2026-12-02, entry (d)):** every "att532 lattice" row below is
> **VOID**. `family_coords("att532", n, ·)` returned **n collinear points** (a
> 38×14 lattice truncated with `P[:n]` keeps only column 0 for n ≤ 12), so the
> m = 8…512 values are the multiplicity of a 1-D point set, not a lattice. The
> "13/32, 16/128, 19/512 optima hit" and the "96 % of (A)-support never
> sampled" headline are **withdrawn**. The corrected measurement is in
> **E-MC-007**: on genuine 2-D instances (3×3 lattice m=8, 4×4 lattice m=6)
> 20 seeds cover **83–100 %** of OPT(I), and no edge ever had q_e = 0 with
> p_e > 0. The rows for uniform / clustered / grid are unaffected.

| family | n | m = \|OPT\| | optima hit by 20 seeds | mean \|q−p\| | p_e>0 but q_e=0 | q_e>0 but p_e=0 |
|---|---|---|---|---|---|---|
| uniform | 6–12 | 1 | 1/1 (always) | 0.0000 | 0 | 0 |
| clustered | 6–12 | 1–4 | **all m** (m/m every row) | 0.000–0.030 | 0 | 0 |
| grid 3×3 | 9 | 8 | 8/8 (6/6 instance seeds) | 0.0347 | 0 | 0 |
| grid 4×4 | 16 | 6 | 5/6 (6/6 instance seeds) | 0.0200 | 0 | 0 |
| ~~att532 lattice~~ | ~~6–12~~ | ~~8–512~~ | **VOID — collinear family** | — | — | — |

1. **(B) ⊆ OPT(I) in every row.** All 720 LKH runs (36 rows × 20) returned an
   optimal tour (`allopt = True`). At n ≤ 12 with a 3 s budget LKH does not
   return sub-optimal tours here — so P0-type error (q_e > 0, p_e = 0) is **0**
   in this setting, unlike the ε-band analysis of E-MC-004.
2. **But (B) ≠ (A): (B) is supported on a small subset of OPT(I).** On the
   att532 lattice the 20 runs produce exactly 13, 16, 19 distinct optimal tours
   (one distinct tour per run — LKH is deterministic given the seed), covering
   13/32, 16/128, 19/512 of OPT(I). **93–97 % of the (A)-support is never
   sampled.** Restricting (B) to OPT(I), its distribution is therefore far from
   uniform: q_e = 0 for many edges with p_e > 0 (7, 13, 24 edges at
   n = 8, 10, 12).
3. **The 11–24 missed (A)-edges are a (B) bias, not an (A) fact.** An engineer
   reading "this edge never appears in 20 runs" would conclude p_e = 0; the
   exact enumeration says p_e ≥ 1/512 (up to 9/512 at n = 12 for edges in
   several optima). This is precisely the EXT1-04 warning.
4. **Where (A) is a point mass there is nothing to miss.** All 21 rows with
   m = 1 (uniform, most clustered) give q_e = p_e exactly: with a unique
   optimum, (B) ⊆ OPT trivialises to (B) = (A) = (C). The distinction between
   (A), (B) and (C) is *only* visible when m ≥ 2 — which in this family set
   means tie-rich or clustered instances.
5. **Mean |q_e − p_e| shrinks with n on the lattice (0.090 → 0.057) while the
   missed-tour count grows (7 → 24)** — a finite-sample effect of 20 draws over
   a growing support (20/512 ≈ 4 % of OPT sampled at n = 12). It is *not*
   convergence to (A).

## Assumptions

- Integer-rounded Euclidean matrices (identical for (A) and (B): the same file
  is written from the same D — no coordinate/rounding ambiguity between the two
  computations).
- (A): exhaustive, n ≤ 12. (B): LKH-3 official binary
  `vendor/lkh3-official/LKH`, `MAX_CANDIDATES = 10`, `TIME_LIMIT = 3 s`,
  `TRACE_LEVEL = 0`, SEED = 1..20, single machine. These numbers are
  **budget- and configuration-specific** and do not describe "LKH" in general.
- "Distinct tours" = distinct undirected edge sets.

## Evidence

- Code: `tsp/analysis/struct/mc_avsb.py`.
- Raw: `research/routes/MC/artifacts/E-MC-005-avsb.json` (per row: m, optima
  hit/missed, \|q−p\| statistics, P0-edge counts, distinct tours, wall time).
- Reproduce:
  `taskset -c 10 .venv/bin/python tsp/analysis/struct/mc_avsb.py --families uniform clustered grid att532 --n 6 8 10 12 --seeds 1 2 3 --S 20 --budget 3 --json OUT.json`

## Counterexamples

- "(B) is a good estimator of (A) when the solver finds the optimum" — false
  whenever m > 20: 20 seeds reach 19/512 of OPT(I) on att532 n = 12, and the
  unseen 96 % is not a tail, it is the body.
- "Edges absent from all runs are absent from all optimal tours" — false on
  every att532 row (24 counterexample edges at n = 12).

## What does NOT transfer to n ≥ 1000

1. **Determinism.** Here (D) had one distinct tour per seed: LKH is not
   randomised *in this regime*. At n = 5000, E-MC-002 shows 273/5000 mean
   symmetric difference across seeds, i.e. (D) has genuine spread. Nothing
   above predicts which regime holds.
2. **B ⊆ OPT(I).** The rows here have B ⊆ OPT only because LKH solves n ≤ 12 to
   optimality in 3 s. At n ≥ 1000 B is supported on *near*-optimal tours and
   P0-type errors reappear (E-MC-004 measured ~30 % for a 1 % band on clustered
   data).
3. **Uniformity within OPT.** We observe a small subset of OPT being visited,
   but we cannot say whether (B) restricted to OPT is uniform over its support.
   With 20 samples on 512 optima no uniformity test has power.
4. **No statement about (A) at n ≥ 1000 follows.** (A) is only known here by
   enumeration; large-n p_e would need a model, not a solver.

## Status

numerically-supported, 2026-12-02. (A) exact n ≤ 12; (B) measured for one
configuration/budget on one machine.

## Dependencies

D-MC-001; E-MC-003; E-MC-002; E-MC-004.

## Implications

- For candidate-set evaluation: any "edge seen in k runs" statistic is a (D)
  statement about a subset of OPT(I); its false-negative rate against (A)
  is 7/32, 13/128, 24/512 = 22 %, 10 %, 4.7 % by n in this family — non-zero at
  every n, and it is invisible without exact enumeration.
- For the programme's (A)-level work: small-n exact enumeration is not merely a
  convenience; it is the only route to p_e, and it directly exhibits the
  (A)/(B) gap that motivates all large-n caveats.

## Open Questions

1. Is (B) restricted to its support ~uniform? Needs far more than 20 seeds; at
   n = 8 with m = 32, 200 seeds would give ~6 draws per visited optimum.
2. Does the missed-edge fraction on lattices decay like 1/S (pure sampling) or
   faster/slower (structural preference)? A 200-seed sweep at n = 8, 10 would
   decide.
3. Does the picture change with MAX_CANDIDATES (10 → 5 → 20)? Candidate-set
   determinism may be the cause of one-tour-per-seed.

## Review Notes

(vacant — for V)
