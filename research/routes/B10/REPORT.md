# B10 — route report (Round 6, block 1)

Owner: b10-mlselect · Date: 2026-12-04 · Domain: ML / IR / algorithm selection.

## What was produced

- `research/domains/B10-ml-algorithm-selection.md` (247 lines).
- 16 technique profiles `K6-B10-001 … -016`, all 15 sections.
  - **Deep dives (10 ≥ 5 required):** `001, 002, 003, 004, 005, 006, 007, 010, 011, 012`.
  - **Deep dives carrying fetched sources with §5 licence read (7 = ≥ half):** `002` (hnswlib
    Apache-2.0, FAISS MIT), `003` (hyperopt BSD-3), `004` (SMAC3 BSD-3, scikit-learn BSD-3),
    `005` (hyperopt BSD-3), `007` (MAPIE BSD-3), `010` (scikit-learn, LightGBM MIT), `012` (Optuna MIT).
  - Remaining deep dives are evidence-carrying without web sources: `001` and `011` rest on the
    in-repo `meta.json` measurement (no web source needed for their numbers).
  - Shallow records: `008, 009, 013, 014, 015, 016`.
- 3 hypotheses `H6-B10-001/002/003`.
- Probe: `tsp/routes/r6_b10/libsel_bound.py` + `__init__.py`; artifact (git-ignored)
  `tsp/routes/r6_b10/data/libsel_bound.json`. No LKH run; single process; ~1 s.
- Rows appended to both INDEX files.

## The diagnostic answer (the user's question)

**Ideal-selector upper bound over the current library.**

Estimator (K6-B10-001): per (instance, budget, seed) cell, `C*(i) = min_a C[i,a]`; selector gap
`G(s) = mean_i (C[i,s(i)]/C*(i) − 1)`; baseline = single best fixed entry (`a*`); honest version =
leave-one-instance-out (LOIO) pick. Run data needed: **one verified `cost_at_budget` per
(instance, budget, seed, library entry)**, same wrapper, same budget definition.

Command:
`OMP_NUM_THREADS=1 .venv/bin/python -m tsp.routes.r6_b10.libsel_bound`
→ `tsp/routes/r6_b10/data/libsel_bound.json` (132 verified runs, 56 cells, 7 families).

| slice | library | cells | single-best gap | LOIO gap |
|---|---|---|---|---|
| A1, 1 s, seed 1 | nn, quadrant, delau_ip0, delau_ip100 | 2 | 79.8 ppm | 520.5 ppm |
| A2, 60 s, seed 1 | 10 `p3_*` tags | 1 (u5k) | 0 ppm | n/a |
| A3, 1 s, seed 1 | 7 entries incl. default | 1 (pr1002) | 0 ppm | n/a |
| B1, 10 s, 2 seeds | alpha, quad, kick, EAX-mixed, EAX-top1 | 8 | 195.9 ppm | 195.9 ppm |

Interpretation: the **ideal-selector gap is ≈ 200 ppm** on the only multi-seed, multi-entry library we
have, and the per-seed winner flips on 2 of 4 instances — so most of it is seed noise (LKH-only
within-cell spread 445–1 468 ppm). The large spreads (up to 30 905 ppm) come from dominated entries
(kick, `CANDIDATE_SET_TYPE=NEAREST`), which no selector needs to learn.

**The user-named {LKH default, LKH QUADRANT/DELAUNAY, EAX} bound is NOT computable from existing
data**: there is no cell in `tsp/runs/` containing both an EAX run and an LKH run of the same
instance+budget+seed other than **one** (`eax_lkh_overlap = 1`); the `r1sched` grid has EAX absent and
`seed1` only; every EAX cell is at n ≤ 2 392 (protocol: EAX comparable only ≤ ~11k). Missing for a
proper bound: EAX and LKH runs on the **same cells** (instance × budget {10 s, 60 s} × seeds {1,2,3})
on ≥ 6 dev instances — ≈ 6 × 2 × 3 × 3 entries ≈ 108 runs ≈ 1.5 CPU-hours at 10 s / 3 h at 60 s.

**Reachable with ≤ 10 cheap features**: at most the ~200 ppm gap, minus the seed floor → **≈ 0 ppm
honestly claimable today**. Break-even (K6-B10-006): `c_f/T_B ≤ p·δ/β`; S1 class-A features are
< 0.2 % of 60 s but > 10 % of 1 s, so selection is admissible only at ≥ 10 s budgets and only if a
library with a ≥ 1 000 ppm LOIO gap exists.

## Top-3 nominations (for block 2 CPU)

1. **H6-B10-002 — configure, don't select.** SMAC3/hyperopt adapter (BSD-3-Clause both). ≤ 1.5 CPU-h;
   supplies the "best fixed config on dev, confirmed on val" baseline the eval protocol already
   demands but the repo lacks. Predicted ≥ 300 ppm over default on ≥ 3/4 dev instances.
2. **H6-B10-001 — settle the selection gap (negative nomination).** ≤ 25 CPU-min for 3 new instances
   × 3 entries × 3 seeds at 10 s. Evidence in hand already points to "below the seed floor"; if
   supported it closes SELECT for this library.
3. **H6-B10-003 — active cell design.** ≤ 60 % of an exhaustive grid to estimate the LOIO gap; repairs
   the ragged library that made the requested upper bound uncomputable.

## What could not be verified

- All `[LIT-UNVERIFIED]` items in the report §9 (SATzilla, SMAC papers, Hyperband, bandit classics,
  irace/ParamILS, Rudin, EAX) — PDFs/pages 403/404 or not fetched.
- S1's per-feature cost classes are nominal until `TABLE_ROUND6.md` exists; the ladder in `K6-B10-006`
  is expressed in S1's class vocabulary, not in measured seconds.
- Whether EAX and LKH at 60 s are budget-comparable (EAX CPU-clock cutoff vs wall) — the protocol
  says label it, and we did not test it.
- No selector was trained or evaluated: no library with a gap exists (that is the result).
