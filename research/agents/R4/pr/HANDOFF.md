# HANDOFF — route PR (probability & statistical laws of good tours), Round 4

- **Status:** continue (block complete for seed (a)/(b); seed (c)/(d) handed on)
- **Date:** 2026-12-02 18:50 Asia/Shanghai
- **Notebook/report:** `research/agents/R4/pr/REPORT.md`
- **Code:** `tsp/routes/r4_pr/` — `hkdp.c` (Held-Karp DP + W table),
  `inst.py` (`enumerate_band`, validated), `gen.py`, `ensemble.py`,
  `laws.py`, `filters.py`, `hyp.py`, `cand.py`, `validate.py`
- **Data:** `tsp/routes/r4_pr/data/ensembles/*.json` (150 instances, git-ignored
  tree — regenerate with the command below)

## Current question (answered this block)

Is there a *provable* probability statement about local structure on small exact
instances that (i) survives at large n and (ii) can rank moves? Answer: the edge
"rank law" of E-MC-001 is reproduced at (A) level (E4-PR-001), but probabi-
listically it has **no headroom** as a static candidate score (E4-PR-003); the
surviving mechanism is the **turn-deficiency** functional of a tour
(T4-PR-002 / L4-PR-001).

## Confirmed facts (with numbers)

1. **Exact (A) ensembles are trivial on generic instances**: m = 1 in 139/150
   instances (all continuous processes), m = 2/3 only on lattices. So every
   tour-level "P(edge in opt)" is a cross-instance average. (Prediction P1 of the
   pre-registration held.)
2. **Rank law at (A) level (E4-PR-001)**: P(opt | rank) = 0.873 / 0.499 / 0.140 /
   0.082 / 0.026 for rank 0..4 (n≥10, pooled, Wilson CIs in the record). Optimal-
   tour rank-0 share 0.553–0.658 across five processes — the same band as
   E-MC-001's 0.564–0.591 (near-optimal, n up to 5000). **Process structure, not
   n, drives candidate loss**: 5-NN misses 12.4 % (cluster), 9.5 % (gmm), 0.6 %
   (grid), 0.0 % (uniform, n-gon) of optimal-tour edges.
3. **Filter economics in tour-edge mass (E4-PR-002)**: rank>3 → 3.9 %,
   covered → 9.9 %, rank>1 → 15.8 %, rank>0 → 40.2 %. The covered filter costs
   6× what the rank filter costs.
4. **Concentration `C` = max leg/(L/n)** of the optimum: n-gon 1.00, grid 1.66,
   uniform 2.05, gmm 3.2, cluster 3.6. **Deficiency `D = 2 − Σ chords/L`**: 0.085
   … 0.506 (grid highest). corr(family C, covered-filter loss) = 0.972 over 5
   families (indicative only).
5. **Candidate-recall ceiling (E4-PR-003)**: 5-NN recall of reference tours
   0.976–0.997 on att532/a280/ch150/pr1002. The small-n probability algebra does
   not transfer (the `alpha` vertex term *costs* 35 pp on att532). Adding rank is
   the only mover — and LKH already does it.

## Completed derivations

- [L4-PR-001](../../lemmas/L4-PR-001-triangle-perimeter-bound.md): **(1)** chord
  law `g² = a²+c²+2ac cos R`, i.e. the exact turn price
  `δ = a+c−g = 4ac cos²(R/2)/(a+c+g)`; **(2)** `δ ~ (ac/(2(a+c)))R²` as `R→0`
  (so no `K·R` bound exists — this killed four drafts); **(5)** suprema of
  `ρ = δ/(R√(a²+c²))`: `2(2−√2)/π² = 0.26370` for `R ≤ π/2`, `√2/π = 0.45016`
  for `R ≤ π`.
- [T4-PR-002](../../theorems/T4-PR-002-turn-deficiency-bound.md): `2L = Σ g_i +
  2 Σ δ_i` (exact), i.e. `D = 2 − Σ g_i/L` is an `O(n)` tour statistic; `D > 0`
  strictly for any simple tour with `n ≥ 4`.

## Falsified / retracted in this block

- "`a + c ≥ g + R·√((a²+c²)/C)` with a constant C": **false** three times over
  (C = 4, 8, and the `(1+cos R)` variant) — see the Correction history of
  L4-PR-001. Root cause: `δ ~ R²`, not `R`.
- "Covered/delaunay edges are ~never optimal": false; 9.9 % of optimal mass.
- An **instrument bug**: the diameter-disk test had inverted sign; the first
  version of E4-PR-002 reported "100 % of optimal mass lost". Corrected and
  recorded in the record.
- "A score learned from small-n optimal sets orders candidates better than
  distance": false at n ≥ 150.

## Open difficulties

1. **Turn-aware filter placement.** The `δ` law gives a valid path filter
   (`|v_i v_k| + δ > Λ ⇒ i–j–k not in an optimal tour of length ≤ Λ`) but a
   *candidate* filter is impractical (arbitrary third vertices — O(n³)). A
   sequential placement (test `δ` at the end of each extension) needs an LKH
   patch + budget experiment — **Lead queue**, not done here.
2. `√2/π` and `2(2−√2)/π²` are grid-verified suprema, not proved
   (O4-PR-003).
3. The E4-PR-003 LKH-recall comparison is an *emulation* (rank-weighted score),
   not a real candidate dump. Re-run with the Lead's `LKH_DUMP_CAND` instrument.

## Next questions (smallest decisive first)

1. **Turn-aware 2-opt for large instances**: on the current best tour, count the
   fraction of improving 2-opt moves that turn `> π/2` at a long leg — if that is
   small, a cheaper move generator is possible (pure Python/offline, free).
2. **Deficiency trajectory in LKH trials** (needs the trial-tour dump, Lead's
   instrument): does `D` decrease over trials before `L` does? If yes, `D` is an
   early-warning state variable — this is the natural successor of MF's "age is
   not a state variable" result.
3. V review of L4-PR-001 / T4-PR-002.

## Repro commands

```bash
cd /home/wufy/projects/LKH3
cc -O2 -Wall -o tsp/routes/r4_pr/hkdp tsp/routes/r4_pr/hkdp.c
.venv/bin/python tsp/routes/r4_pr/validate.py                 # bad 0 of 180 / 90
.venv/bin/python tsp/routes/r4_pr/ensemble.py 8,10,11,12,13,14 1,2,3,4,5
.venv/bin/python tsp/routes/r4_pr/laws.py
.venv/bin/python tsp/routes/r4_pr/filters.py
.venv/bin/python tsp/routes/r4_pr/hyp.py --check ; .venv/bin/python tsp/routes/r4_pr/hyp.py --const
.venv/bin/python tsp/routes/r4_pr/cand.py att532
```

## Confidence

- Exact ensemble machinery: **high** (two independent validations).
- Rank-law numbers: **high** (exact, Wilson CIs at n ≤ 14).
- Filter economics: **high** (exact counts; the model is a definition).
- L4-PR-001 §1/§2 and T4-PR-002 §1: **high** (elementary proofs).
- L4-PR-001 §5 constants: **medium** (grid-verified, unproved).
- E4-PR-003: **medium** (emulated LKH recall, four instances, near-optimal
  reference tours).
