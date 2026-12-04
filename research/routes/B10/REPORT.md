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

## The diagnostic answer (the user's question) — corrected 2026-12-04

Estimator (K6-B10-001): per (instance, budget, seed) cell, `C*(i) = min_a C[i,a]`; selector gap
`G(s) = mean_i (C[i,s(i)]/C*(i) − 1)`; baseline = single best fixed entry (`a*`); honest version =
leave-one-instance-out (LOIO) pick. Run data needed: **one verified `cost_at_budget` per
(instance, budget, seed, library entry)**, same wrapper, same budget definition.

Command:
`OMP_NUM_THREADS=1 .venv/bin/python -m tsp.routes.r6_b10.libsel_bound`
→ `tsp/routes/r6_b10/data/libsel_bound.json` (fields `subsets`, `overlap_revised`, `slices`).

**Subset chain (point 1).** `tsp/runs/` contains **195 `meta.json` files in 7 families** (58 `eax`,
91 `r1sched`, 40 `sd_dev_*`, 3 `lkh`, 3 unverified `largen`); **132** are verified with a cost field;
those rows form **56 cells**, **21** of which hold ≥ 2 entries. The slices use **131** rows (one row
carries two entries). "132 verified runs" was a row count, not a cell count.

| slice | library | cells | single-best gap | LOIO gap |
|---|---|---|---|---|
| A1, 1 s, seed 1 | nn, quadrant, delau_ip0, delau_ip100 | 2 | 79.8 ppm | 520.5 ppm |
| A2, 60 s, seed 1 | 10 `p3_*` tags | 1 (u5k) | 0 ppm | n/a |
| A3, 1 s, seed 1 | 7 entries incl. default | 1 (pr1002) | 0 ppm | n/a |
| B1, 10 s, 2 seeds | alpha, quad, kick, EAX-mixed, EAX-top1 | 8 | 195.9 ppm | 195.9 ppm |

**Plainly: no cell contains all of {LKH default, LKH QUADRANT, EAX}** (count 0). The named library
does not exist in the data. The EAX/DELAUNAY pairing that does exist is two single-seed `r1sched`
cells (fnl4461, pcb3038 at 1 s) with no EAX run in them.

**Overlap (point 2).** `eax_lkh_overlap = 1` is **withdrawn** — an artefact of joining the trees on a
byte-exact instance string (EAX names `u5000`/`u1000` where LKH names `u5k`/`u1k`) and of collapsing
all EAX parameter variants into one entry. Recomputed with a corrected key:
**3 cells on 2 instances** (eil101 5 s, pr2392 60 s, pr2392 120 s), all single-seed.

**Noise floor (point 4).** Excluding dominated entries (`kick`, `*_nn`, `*_alpha_ip0_mc10`,
`*_pop_ip0`, EAX `pop*_off*`): per-cell spread **371–4 350 ppm** on B1 (160–4 608 ppm over all
multi-entry cells); a single entry's between-seed range **0.00–1.14 %**. The largest gap between the
leading and second entry is **2 649 ppm** (d1291, seed 2, where quadrant's seed range is 784 ppm); the
four-instance average leading gap is **987 ppm**.

**Conclusion (point 5), restated with corrected numbers.** The ideal-selector gap is **195.9 ppm**; the
per-instance noise floor of a leading-entry choice is **987–2 649 ppm** (≈3–4× at d1291 where the
winner is identifiable from two seeds, ≈3× on the four-instance average) and the per-cell spread among
non-dominated entries is **371–4 350 ppm**. **Gap/floor ≈ 0.07–0.20** — the selectable signal is
several times *below* the noise, not merely "≈ the gap". The conclusion stands and is stronger than
the first version, which understated the floor (445–1 468 ppm) and so understated the case.
Reachable with ≤ 10 cheap features: at most 195.9 ppm, i.e. **nothing honestly claimable** at the
replications available. Break-even (`K6-B10-006`): `c_f/T_B ≤ p·δ/β`; S1 class-A features are < 0.2 %
of 60 s but > 10 % of 1 s.

**Trial logs.** The host has **1 371 `trials.csv`** (not 25, as an earlier note said), but
`vendor/builds/r4-src/SRC/FindTour.c:86-96` writes only `trial,time_s,cost,penalty,improved,prec`.
Any policy needing trial *content* needs an instrument extension first (`K6-B10-003`, `K6-B10-015`).

## Correction history (route level)

Corrections 2026-12-04 after AUD-V-6-001 / S2. Sentences changed, quoted as first written:

1. *"`libsel_bound.json`, 132 verified cells, 7 families"* → 132 is the verified-**row** count of 195
   `meta.json`; the rows form 56 cells (21 multi-entry).
2. *"the only EAX/LKH overlap is a single cell (`eax_lkh_overlap = 1`)"* → **withdrawn**; real overlap
   3 cells on 2 instances, all single-seed; the 1 survives only as
   `overlap_revised.old_definition_string_join`.
3. *"the LKH-only spread ranges 445–1 468 ppm"* → replaced by the non-dominated spread 371–4 350 ppm
   (B1) and per-entry seed range 0.00–1.14 %; the 445–1 468 ppm construction mixed normalisers and
   included the dominated `kick` entry.
4. *implication that a comparable {default, QUADRANT, EAX} library exists* → 0 cells contain all three;
   stated plainly in §"The diagnostic answer" and in `K6-B10-001` §11.1.
5. *the earlier statement that the host has 25 `trials.csv`* → 1 371 files; the field set (six columns)
   is the actual blocker.

Other files corrected in place with their own `## Correction history`: domain report, `K6-B10-001`,
`K6-B10-003`, `K6-B10-004`, `K6-B10-011`, `K6-B10-015`, `H6-B10-001`.

## Top-3 nominations (for block 2 CPU)

1. **H6-B10-002 — configure, don't select.** SMAC3/hyperopt adapter (BSD-3-Clause both). ≤ 1.5 CPU-h;
   supplies the "best fixed config on dev, confirmed on val" baseline the eval protocol already
   demands but the repo lacks. Predicted ≥ 300 ppm over default on ≥ 3/4 dev instances.
2. **H6-B10-001 — settle the selection gap (negative nomination).** ≤ 25 CPU-min for 3 new instances
   × 3 entries × 3 seeds at 10 s. Evidence in hand already points to "below the seed floor"
   (195.9 ppm gap vs 987–2 649 ppm floor); if supported it closes SELECT for this library.
3. **H6-B10-003 — active cell design.** ≤ 60 % of an exhaustive grid to estimate the LOIO gap; repairs
   the ragged library that made the requested upper bound uncomputable.

## What could not be verified

- All `[LIT-UNVERIFIED]` items in the report §9 (SATzilla, SMAC papers, Hyperband, bandit classics,
  irace/ParamILS, Rudin, EAX) — PDFs/pages 403/404 or not fetched.
- S1's per-feature cost classes are nominal until `TABLE_ROUND6.md` exists; the ladder in `K6-B10-006`
  is expressed in S1's class vocabulary, not in measured seconds.
- Whether EAX and LKH at 60 s are budget-comparable (EAX CPU-clock cutoff vs wall) — the protocol
  says label it, and we did not test it. The corrected overlap (3 single-seed cells) is too small to
  even check it.
- The dominance labelling is ours: the EAX `pop*_off*` variants are declared dominated from the two
  `u5000` 20 s cells (they are 22 654–44 802 ppm behind the best of their own cell) and from `u1000`
  where all six share one cost. Any change to that set changes the non-dominated spread quoted above —
  the probe and `K6-B10-011` list the set explicitly so it is auditable.
- No selector was trained or evaluated: no library with a gap exists (that is the result).
