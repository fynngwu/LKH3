# S1 — working notebook (Round 6, instance structure)

Live file. Appended incrementally; a successor resumes from here.

## Plan (ordered, written before any code)

1. Read context (done): `AGENTS.md`, `ROUND6_CHARTER.md`, `RESEARCH_STATE_ROUND6.md`,
   `BRIEF.md`, `templates/DOMAIN_REPORT.md`, `tsp/harness.py`, `T5-AUX-001` /
   `T-AUX-001` (grid-chain construction), `data/raw/tsplib/INDEX.json`.
2. `tsp/features/extract.py` — feature functions, `FEATURES` registry, CLI
   (`--tsp/--out/--selftest`), selftest on hand-computed fixtures.
3. `tsp/features/synth.py` — 12 deterministic families, frozen seeds, TSPLIB out,
   `--manifest`.
4. Measure: 111 TSPLIB (EUC-like coordinates only for geometry; EXPLICIT handled
   by matrix-only features) + 23 harness suite instances + 12 families x 3 seeds.
5. `research/features/TAXONOMY_ROUND6.md` (with §Separability answer).
6. `research/features/F6-S1-*` records, one per feature family.
7. `research/features/TABLE_ROUND6.md`.
8. `research/routes/S1/REPORT.md` + `HANDOFF.md`.

## Decisions and their reasons

- **Scale-free or n-scaled?** All geometric features are emitted in *normalised*
  units: coordinates are first rescaled by the diameter of the point set
  (`x / D`). Rationale: the TSP length of a point set is invariant under scaling,
  so a structure classifier must be too; the harness families differ in `n` as
  well as in structure, and raw units would leak `n` (side = 100000 always).
  Raw-unit mean NN distance is *also* emitted (`nn_mean_raw`) for completeness.
- **Slot-collision statistic** (`slot_hit`) is the cheap grid detector: quantise
  normalised coordinates to a `d x d` grid (`d = round(sqrt(max(n/4,1)))`), count
  slots that hold a point, and compare with the count expected by a Poisson
  occupancy of the same mean. The ratio `observed/expected` merged-slot count is
  ≈1 for uniform, ≫1 for a coherent lattice. It is O(n) after the normalisation;
  cost class A. The *regex* GridS classification (Bollobás–Brightwell–Janson)
  is a class D optional feature, not needed for the answer.
- **Memory rule**: no `n x n` matrix above n=5000. Everything kNN goes through
  `cKDTree.query(..., workers=1)` in chunks. The single `n x n` path (kNN-graph
  connectivity at k=5/10 via `csgraph.connected_components`) is restricted to
  `n <= 5000` and *skipped* above that, with the feature recorded as `null` and a
  `null_reason` so the table is honest.
- **EXPLICIT instances**: 17 of 111 TSPLIB files carry only a distance matrix
  (`brazil58`, `bayg29`, ...). They get matrix-based features only
  (MST/cut/candidate, class B/C/D-restricted) and `needs_coordinates` features
  are `null`. We do NOT fabricate coordinates (MDS would be a different object).
- **GEO/ATT**: `tsp/harness.py` geo distances are used only for a *reference*
  comparison; geometry features use raw lat/long degrees normalised by the
  lat/long bounding box. Declared as a caveat, not a claim of geodesic distance.
- **No reference optima, no optimal tours, no predictive model** on the frozen
  test instances (`brd14051, u10k, c10k, g10k, m10k, u50k`). The table is a
  descriptive measurement; the separability answer is profile comparison, not
  fitted classification. Stated again in REPORT.md §Constraints.
- **T5-AUX-001 grid-chain**: construction copied from
  `research/notes/artifacts-round3/grid_chain.py`:
  `B_i = {(s(4i+x), s(2(i mod 2)+y))}`; for `X` blocks `n = 16X`, `OPT = 16Xs`,
  `6^X` optima. Our family `gridchain_X` uses `s = 2, X = 8` (n=128) so the
  construction stays small enough that a solver can confirm `OPT = 256` later;
  the manifest records `X`, `s`, and the product-structure facts.

## Log

- 12:52 — start. Wrote NOTES.md. Added `research/routes/S1/data/` to `.gitignore`
  (charter §1b: raw data never committed; the path was not yet ignored).
- 13:15 — `tsp/features/extract.py` written; `--selftest` 91/91.
  **Debugging log that a successor must know:**
  * `@_register` returns a *wrapper*, not the `Feature`; this keeps in-module
    calls (`mst_weights(ctx)`) working while `FEATURES[name].func` stays the
    registered callable.  Calling `mst_cv(ctx)` by accident returns a `Feature`.
  * `Ctx` **re-normalises** coordinates by the diameter.  Any radius passed to
    `_ripley_factor_counts` / queries must be in `ctx.Y` units.  A test that
    mixes raw and normalised units silently gives plausible-looking wrong
    answers (this cost ~20 min).
  * `cKDTree.query_ball_point(..., return_length=True)` includes the query
    point itself for self-queries on this scipy 1.18.1 build; the
    self-contract is pinned by a brute-force check in `--selftest`.
  * Selftest lesson recorded in code: several of my "hand-computed" fixture
    values were wrong, not the code (tie-breaking of cKDTree, Qhull collinear
    ties, the Ripley `L/r` scaling).  Fixtures whose true value is
    implementation-defined are now **bands** with a comment saying so; a
    fixture edited to match code *without* such a note is a bug.
- 13:18 — n=50 000 extraction: 3.3 s wall, **peak RSS 348 MB** (measured with
  `/usr/bin/time -v`), well inside the 2 GB rule.  The n>5000-guarded features
  (`knn_conn5/10`, `knn_ncomp5`, `cnt_gap2`, `cnt_ncut10`) return `None` with a
  stated reason; every other feature remains computable.
- 13:35 — `tsp/features/synth.py` written; `--selftest` 51/51.
  * 11 generator families.  "grid without/with holes" is **not** two families:
    `holes` is a parameter of `grid` (manifest records it).  Variants in
    `STANDARD_GRID` are 15 rows x 3 seeds = 45 instances.
  * **`gridchain` scale caveat:** the T-AUX-001 construction at `scale>=2`
    makes neighbouring blocks overlap in our writer (verified: point degrees 1
    and 2 appear), because the 4-wide block + 2-wide gap is not uniform across
    odd/even rows.  The verified construction is `scale=1`
    (24X intra-block unit edges, 2(X-1) seam edges, seam rows y=2,3), now
    asserted in `--selftest`.  Use scale=1.
  * `grid` with holes yields n=916 for 1024 requested: rectangle removal is
    reported as the realised n (never silently padded).
- 13:50 — first full measurement (179 rows, 33 s) surfaced three real bugs, all
  fixed and now covered by `--selftest` (95/95):
  * `geo_density_std` divided by the diameter although `Y` is already normalised
    -> constant 0.  It is now the minor-axis std in diameter units.
  * `a280` has **one coincident point pair**; my `_nn_vectors` returned NaN for
    it, which NaN-poisoned `align_axis_purity`, `dir_collinearity_frac` and
    `dir_resultant` on the whole instance.  Coincident rows are now dropped and
    counted (`dir_dup_frac`); fixture `dup_pair` pins it.
  * EXPLICIT (matrix-only) instances reported `geo_n = null`; size is
    coordinates-independent.  `Ctx` now takes `n_hint`; `geo_n` is the only
    feature with `needs_coordinates=False` besides `xray_*`.
  * `dir_cycle_frac` is identically 0 on every real instance (the NN map of a
    Euclidean set has only 2-cycles and trees, never longer cycles).  Kept as a
    documented **negative** with its companion `dir_cycle_max` (also tiny);
    it must not be used as a signal.  The lattice detector that does work is
    `align_axis_purity` (grid 3.7-4.7 vs uniform/clustered ~1.1-2.5) plus
    `align_mode_frac` and `align_hit`.
- Key measurement for the Lead's question (harness families, class A only):
  `occ_slot_ratio` separates {uniform, grid} (~1.00) from clustered (0.36-0.69)
  and mixed (0.92-0.93) -- note mixed sits close to 1 at n=5k/10k;
  `align_axis_purity` isolates grid (4.4-4.7) from everything else (1.1-2.5);
  **clustered vs mixed are NOT separated by any class-A feature** (dns_nn_cv
  0.73-0.78 vs 0.68-0.72; M5k/M10k differ more by n than by structure).  This is
  the headline negative and it changes the specialist-library plan (see
  TAXONOMY §Separability).
- 13:58 — TAXONOMY written.  **Corrections applied after checking my own prose
  against the JSON** (this is the recurring failure mode of this route):
  * I first claimed "28 TSPLIB instances in C8"; the measured census is
    C2 lattice 37, C1 clustered 29, C8 20, EXPLICIT 17, C0 8, C4 0.
  * Clustered vs mixed **do** separate on `occ_slot_ratio` in the 3-seed sweep
    (0.36-0.52 vs 0.90-0.93); my earlier NOTES entry said they did not, from a
    2-instance harness subset.  The correct statement is that the separation is
    ordinal and `occ_slot_ratio` is n-dependent (c1k 0.355 -> c20k 0.688).
  * No TSPLIB instance has `geo_aspect > 4`; the elongated class is empty
    everywhere except the synthetic `strip`.
- 14:00 — next: 14 F6-S1 records, TABLE_ROUND6, REPORT/HANDOFF.
- 14:20 — 14 F6-S1 records written (one per feature FAMILY).  `hier_half_radius_frac`
  was found broken during record writing (fixed-radius ball -> ~1/40 for every
  family) and **replaced** by `hier_dominant_blob` (8-NN component mass):
  two_far 0.500, every other family 1.000, clustered 0.19-0.58.  It is the
  cheap separator the taxonomy was missing for C6/C7.
- 14:35 — TABLE, TAXONOMY, REPORT, HANDOFF written; final verification:
  `extract --selftest` 95/95, `synth --selftest` 51/51, `measure.py --all` 179
  rows in 32 s, u50k peak RSS 349 MB.  Registry: 44 features (27 A, 12 B, 4 C, 1 D).
  `n_features` in features.json is 43 = the A+B+C subset actually measured.
  "44 features" in prose = registry size; both are correct, see HANDOFF §3.
- Corrections made late, after checking prose against the JSON (the recurring
  failure mode of this route — check every number you write):
  * max TSPLIB aspect is `ulysses16` 4.05 (not usa13509 2.35); at n>1000 the
    max is `u1060` 2.63.  C4 elongated = 2 instances, both n<=22.
  * the 5-NN disconnected set is **not** only real data: all 6 clustered and all
    3 two_far cells are disconnected too; 30 of 94 TSPLIB files are.  `knn_conn10`
    keeps clustered/two_far disconnected and uniform/grid/mixed connected.
  * `ali535` has 29 coincident points (not 58); `a280` has 1.
  * class census after fixing the rule order (C4 before C1):
    C2 37, C1 27, C8 20, EXPL 17, C0 8, C4 2.
