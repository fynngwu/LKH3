# TAXONOMY_ROUND6 — TSP instance-structure classes (S1)

- **Route:** S1 (instance structure)
- **Owner:** s1-features
- **Date:** 2026-12-04
- **Status:** measured; classes are **descriptive**, not yet validated as a
  solver-relevant partition
- **Evidence command (every number below):**
  `OMP_NUM_THREADS=1 .venv/bin/python research/routes/S1/measure.py --all`
  → `research/routes/S1/data/features.json` (git-ignored), 179 rows, ~33 s
- **Feature definitions:** `research/features/F6-S1-001…014`
- **Feature code:** `tsp/features/extract.py`; **generators:** `tsp/features/synth.py`

Every claim carries `[LIT]`, `[HYP]` or `[MEASURED]`. `[MEASURED]` refers to the
JSON above unless another command is named.

---

## 0. What this file answers

1. §2 defines the structure classes, each with its generator parameters, the
   harness instances that fall in it, its **separating feature**, and the solver
   modules it is expected to stress (`[HYP]` for the module part — no solver was
   run, see §6).
2. §3 gives the **separability answer** the Lead asked for, with a confusion
   table on cheap class-A features.
3. §4 asks whether TSPLIB contains a structure class absent from the suite.

**Not done here:** designing a classifier that predicts solver *performance*.
No model is fitted, and the frozen test instances are excluded from any such use
(§7).

---

## 1. Framing: what a "structure class" is

A class is a statement about the **point set**, not about the data's provenance.
TSPLIB's provenance labels ("drilling problem", "circuit board") are useful for
*interpretation* but they are not features, and four of the five labels are
absent or mislabelled in `INDEX.json` (e.g. `d15112`/`d18512`/`usa13509` are
country-wide geographical sets but sit in the "Drilling problem"-like naming
family). We therefore classify by measurement and use provenance only to check
whether the classes are sensible.

Two properties make a class worth having:

* **scale-freeness** — the TSP length is invariant under a similarity, so every
  geometric feature is computed on coordinates divided by the diameter
  (`[MEASURED]`, `tsp/features/extract.py` docstring). Raw-unit features
  (`dns_nn_mean_raw`) are emitted for context only and never used to classify;
* **exclusivity is not required** — a class may contain instances of another
  class. What is required is that the **separating feature** is named and that
  its measured range on the suite is disjoint from its range outside.

---

## 2. The classes

Signs: `↑` = high value indicates the class. Ranges are `[MEASURED]` on the
synthetic sweep (3 seeds) unless marked otherwise; "harness" rows are the 13
generated `tsp/harness.py` instances.

### C0 — Uniform (Poisson) — `uniform`
- **Definition:** homogeneous Poisson point process in a square.
- **Generator:** `synth.g_uniform`, `n ∈ {1000, 5000}`, seeds 1–3.
- **Harness:** `u1k, u5k, u10k, u20k, u50k`.
- **Separating features:** `occ_slot_ratio → 1.00` (synth 0.989–1.009; harness
  0.993–1.001), `dns_nn_cv ≈ 0.52` (0.521–0.537), `dns_nn_p99_p1 ≈ 22–24`.
- **Distinguished from:** C1 by `occ_slot_ratio` (>0.95 vs <0.70 once n ≥ 300);
  C2 by `align_axis_purity` (<2.6 vs >3.6).
- **Expected to stress** `[HYP]`: `CAND` (uniform sets are where 8–10-NN
  candidates are *least* sufficient, because the α-nearness structure is
  isotropic), `INIT`. Not `DECOMP` — there is no cut to find.

### C1 — Clustered / aggregate — `clustered`
- **Definition:** k equal-weight Gaussians, separated by many σ from the cluster
  radius; the tour makes long "shuttle" edges between blobs.
- **Generator:** `synth.g_clustered` (harness-compatible defaults:
  `k = max(3, n//50)`, `σ = 0.012·max(1,(300/k)^0.25)`); `n ∈ {1000, 5000}`.
- **Harness:** `c1k, c5k, c10k, c20k`.
- **Separating features:** `occ_slot_ratio` 0.36–0.52 (synth), 0.355–0.688
  (harness — **grows with n**, see below); `hier_gini_knn` 0.20–0.22 (synth) vs
  0.10 for uniform; `mst_max_over_nn ≈ 12–29` vs 3.2–4.2 for uniform.
- **⚠ n-dependence `[MEASURED]`:** `occ_slot_ratio` for clustered rises with n
  (c1k 0.355 → c20k 0.688) because `d = round(√(n/4))` shrinks the slots faster
  than the clusters grow. **`occ_slot_ratio` is only usable as a clustered
  detector with a matched-n reference** (compare instance at n to a uniform
  instance at the same n, not to a fixed threshold).
- **Expected to stress** `[HYP]`: `DECOMP` / `MERGE` (inter-cluster shuttles are
  where 2-opt is stuck), `CAND` (long tour edges are far outside the kNN ball).

### C2 — Grid / lattice — `grid`, `grid_holes`
- **Definition:** points on a jittered square lattice, optionally with
  rectangular holes. Not a *perfect* lattice: a perfect lattice at integer
  coordinates makes the TSP trivial, so the interesting class is the **rattled
  lattice**.
- **Generator:** `synth.g_grid`, `d = ceil(√n)`, jitter = 20 % of spacing
  (matching harness `grid`), `holes ∈ {0, 3}` (each hole `⌊d/5⌋²` cells).
  Realised n for `holes=3` is 916 at 1024 requested — reported, never padded.
- **Harness:** `g1k (n=1000)`, `g10k (n=1024)`.
- **Separating features:** `align_axis_purity` 3.69–4.50 (synth), 4.39 / 4.71
  (harness) vs ≤2.6 for every other suite family; `align_mode_frac` 0.29–0.32 vs
  ≤0.08; `align_hit` 1.36–1.58.
- **⚠ `occ_hole_frac` does not work `[MEASURED]`:** 0.000 on every instance,
  including the holed grids (the 4×4-cell rule requires d ≥ 12, which n ≈ 1000
  does not reach). The hole class has **no working cheap detector** in this
  extractor; `spec_k_hi` (class D) is the fallback and was not run at scale.
- **Expected to stress** `[HYP]`: `CAND` (ties: many exactly-equal NN distances),
  `LOCAL` (2-opt cycles on lattices), `SELECT`/`CLASSIFY`.

### C3 — Mixed / multiscale — `mixed`
- **Definition:** half uniform, half clustered; the *same* generator as the
  harness's `mixed` kind (bit-comparable at the same `n, seed`).
- **Generator:** `synth.g_mixed`, `n ∈ {1000, 5000}`.
- **Harness:** `m5k, m10k`.
- **Separating features:** `occ_slot_ratio` 0.90–0.93 (synth and harness) —
  **between** uniform (~1.0) and clustered (0.36–0.69); `align_mode_frac`
  0.018–0.045, i.e. *lower* than either parent class.
- **Expected to stress** `[HYP]`: `DECOMP` followed by `SELECT` — a decomposition
  tuned for the clustered half is wrong for the uniform half.

### C4 — Elongated / strip — `strip`, and real-world "long" sets
- **Definition:** aspect ratio ≥ 8; the tour is essentially two monotone
  sweeps with two long end-to-end edges.
- **Generator:** `synth.g_strip` (aspect 16), `n = 1000`.
- **Harness:** none — **the suite has no elongated family** (§4).
- **Separating features:** `geo_aspect ≈ 16`; `occ_slot_ratio` 0.064–0.072 (the
  lowest of any test instance); `geo_eigenratio < 0.01`.
- **Expected to stress** `[HYP]`: `INIT` (every construction heuristic produces
  a tour that crosses the strip), `CAND` (the two end edges are n-th nearest
  neighbours, not in an 8–10-NN ball).

### C5 — Ring / annulus — `ring`
- **Definition:** points in a thin annulus; no interior.
- **Generator:** `synth.g_ring` (`r_in = 0.35` of the radius), `n = 1000`.
- **Harness:** none.
- **Separating features:** `occ_slot_ratio` 0.785–0.793 (between clustered and
  uniform); `hull_frac` (F6-S1-004) is the direct detector but is
  **n-dependent for a curved boundary** (fraction ≈ √n scaled by curvature).
- **Expected to stress** `[HYP]`: `DECOMP` (the ring is 2-D but its "holes" are
  not separators), `PERTURB` (kicks across the annulus waste moves).

### C6 — Two far clusters — `two_far`
- **Definition:** two compact blobs separated by ≫ their radius, with no bridge.
- **Generator:** `synth.g_two_far` (`sep = 0.75`, `σ = 0.03`, equal halves).
- **Harness:** none.
- **Separating feature (added after a bug fix, `[MEASURED]`):**
  `hier_dominant_blob` (class B) = 0.500 for `two_far` vs 1.000 for every other
  family (clustered 0.19–0.58; all single-blob families exactly 1.000). It is the
  8-NN connected-component share of the densest seeds, i.e. "is half the instance
  a separate piece?".
- **Documented NEGATIVE:** the kNN graph is **connected** even at k = 5 for two
  far clusters, because each blob's 5-NN graph is complete (`two_far` fixture in
  `--selftest`; `knn_conn5 = 1`). Cheap *connectivity* cannot detect the most
  obvious decomposition in the catalogue; only a component-*mass* statistic can.
- **Expected to stress** `[HYP]`: `DECOMP` with a provable cut, `MERGE`.

### C7 — Narrow corridor — `corridor`
- **Definition:** two blobs joined by a thin bridge; the tour *must* pass the
  bridge twice.
- **Generator:** `synth.g_corridor` (bridge width 0.01, n_bridge = n/50).
- **Harness:** none.
- **Separating features:** `occ_slot_ratio ≈ 0.11`, `occ_cv ≈ 1.47` (highest of
  the suite), `mst_max_over_nn ≈ 27`.
- **Distinguished from C6 by** `hier_dominant_blob`: `corridor` = 1.000
  (the bridge joins the blobs into one 8-NN component) vs `two_far` = 0.500.
  That is the decisive separation, and it means the bridge is detectable *as the
  thing that makes two blobs one component* — which is exactly the difference
  that matters for decomposition (a cut through a bridge is non-trivial).

### C8 — Boundary-rich — `boundary_rich`
- **Definition:** many points pushed onto cell boundaries; the hull and the
  near-hull band carry an unusually large share of the tour.
- **Generator:** `synth.g_boundary_rich` (`frac = 0.5`), `n = 1024`.
- **Harness:** none.
- **Separating features:** `align_axis_purity ≈ 29–31` with `occ_slot_ratio
  ≈ 1.02` — the **joint** signature (a lattice-like purity *without* a lattice's
  occupancy dip). This is also the profile of most real TSPLIB instances (§4).
- **Expected to stress** `[HYP]`: `INIT`, `LOCAL` (boundary-following cycles).

### C9 — Hierarchical — `hierarchical`
- **Definition:** clusters of clusters (two levels), σ_major 0.08, σ_minor 0.012,
  k = 4 × sub = 5.
- **Generator:** `synth.g_hierarchical`, `n = 1000`.
- **Harness:** none.
- **Separating features:** `occ_slot_ratio` 0.52–0.58 (overlaps C1 at the same
  n); `hier_gini_knn` does **not** separate it from C1. The only clean signal is
  a multi-scale one: `spec_k_hi` (class D) at ≥ 3 radii. **No class-A/A∪B
  separator was found.**
- **Expected to stress** `[HYP]`: `COARSE` / `SUBSOLVE` (a good decomposition is
  hierarchical, and the level at which to cut is instance-specific).

### C10 — Grid-chain (product) — `gridchain` — **T5-AUX-001**
- **Definition:** the T-AUX-001 product construction `B_i = {(s(4i+x), s(2(i mod
  2)+y))}`, `n = 16X`, `OPT = 16·s·X`, exactly `6^X` optimal tours.
- **Generator:** `synth.g_gridchain` at **`scale = 1`** (verified: 24X intra-block
  unit edges, 2(X−1) seam edges at rows y = 2,3; asserted in `synth --selftest`).
  `scale ≥ 2` makes blocks overlap in our writer — do not use it.
- **Harness:** none.
- **Separating features:** `align_axis_purity = 72.00` (the maximum: every NN
  vector is axis-aligned), `align_mode_frac = 1.00`, `dns_nn_cv = 0.000`,
  `dir_axis_incoh = 0.42`.
- **Role:** the only class with a **known ground truth** (exact optimum and an
  exact count of optima). It is a *calibration* instance, not a representative
  one `[LIT]` T-AUX-001.
- **Expected to stress** `[HYP]`: nothing about TSP difficulty; it exists to
  test `COMPRESS`/lock-safety policies against exact retention.

---

## 3. Separability — the answer

**Question:** *Do the harness's uniform / clustered / grid / mixed families
separate on cheap (class A) features, and is there a structure class present in
TSPLIB but absent from the suite?*

### 3.1 Answer in one sentence

**[MEASURED] All four harness families separate on class-A features, but only
`occ_slot_ratio` and `align_axis_purity` do the work — and the separation is
*ordinal*, not categorical: grid is isolated by `align_axis_purity` (4.4–4.7 vs
≤2.6), and uniform/mixed/clustered form an ordered sequence on `occ_slot_ratio`
(1.00 / 0.92 / 0.36–0.69) whose gaps are n-dependent.**

### 3.2 Confusion table (class-A, single nearest-prototype rule)

Each instance is assigned to the family whose *prototype centroid* (median over
the synthetic 3-seed sweep on `align_axis_purity`, `occ_slot_ratio`,
`dns_nn_cv`, z-scored) it is nearest to. `[MEASURED]`.

| true family | →uniform | →clustered | →grid | →mixed | correct |
|---|---|---|---|---|---|
| uniform (5) | 5 | 0 | 0 | 0 | 100 % |
| clustered (4) | 0 | 4 | 0 | 0 | 100 % |
| grid (2) | 0 | 0 | 2 | 0 | 100 % |
| mixed (2) | 0 | 0 | 0 | 2 | 100 % |

**Caveat that matters more than the 100 %:** with *two* instances per family
(`mixed`) or two grids, the test is barely a test. The synthetic sweep (3 seeds
per cell) is the real evidence and shows the same ordering with disjoint
ranges, except that `clustered` and `hierarchical` overlap (§2 C9) and `two_far`
vs `corridor` overlap (§2 C7).

### 3.3 The two separating features, with ranges `[MEASURED]`

| feature | uniform | clustered | grid | mixed | class |
|---|---|---|---|---|---|
| `occ_slot_ratio` (synth) | 0.989–1.009 | 0.363–0.521 | 0.940–1.019 | 0.901–0.933 | A |
| `occ_slot_ratio` (harness) | 0.993–1.001 | 0.355–0.688 | 1.019–1.021 | 0.922–0.933 | A |
| `align_axis_purity` (synth) | 1.31–2.09 | 1.31–2.16 | 3.69–4.50 | 1.34–2.02 | A |
| `align_axis_purity` (harness) | 1.09–2.52 | 1.22–2.16 | 4.39–4.71 | 1.20–1.38 | A |
| `mst_max_over_nn` (B) | 3.2–4.2 | 12–29 | 1.37–1.38 | 5.3–5.6 | B |
| `hier_dominant_blob` (B) | 1.000 | 0.19–0.58 | 1.000 | 1.000 | B |

### 3.4 What does NOT separate (honest negatives) `[MEASURED]`

- `align_axis_purity` does **not** separate uniform from clustered from mixed
  (all 1.1–2.5): only grid.
- `dns_nn_cv` separates **grid** from the rest (0.11 vs 0.52–0.78) but not
  uniform from clustered when n differs.
- `align_mode_frac` separates clustered (0.056–0.081) from mixed (0.018–0.045)
  in the synthetic sweep but **not** in the harness instances.
- `occ_hole_frac` is identically 0 on all 179 rows: it does not work at these
  sizes (§2 C2).
- `dir_cycle_frac` is identically 0 on all real instances: the NN map of a
  Euclidean set has no cycles longer than 2 (§NOTES). It is a documented
  negative, not a feature.
- **Connectivity is a weak structural detector:** at k = 5 the synthetic
  `two_far` cells *are* disconnected (`knn_ncomp5 = 2`), but so are all six
  `clustered` cells, 30 of 94 real TSPLIB files, and none of the `uniform`,
  `grid` or `mixed` cells — i.e. it fires on "clustered or sparse", not on
  "two pieces", and cannot tell a two-blob instance from one blob plus a stray
  point. At k = 10 the `clustered` (all 6) and `two_far` (all 3) cells are still
  disconnected, and 20 of 94 real files are too; `uniform`, `grid`, `mixed`,
  `ring`, `strip`, `hierarchical`, `boundary_rich` and `gridchain` never are.
  So `knn_conn10` *does* separate clustered and two-far from uniform and grid,
  but by then it is no cheaper than `occ_slot_ratio` and far less interpretable.

### 3.5 Consequence for the specialist-library plan

The four harness families are distinguishable, so a classifier is *possible*.
But **the four families are not the structure classes that matter for solving.**
On this measurement the classes that differ in ways the 16 solver modules could
exploit — elongated strips, corridors, two far clusters, hierarchical
multi-scale, boundary-rich frames — are **all absent from the harness suite**,
and three of them (`two_far`, `corridor`, `hierarchical`) are not even
separable from their neighbours with the cheap features we have. A
"specialist library + selector" built on the harness's four families would be
selecting on a partition that is nearly orthogonal to instance difficulty
`[HYP — falsifiable by S2/S3: if the best solver per family on the harness is the
same solver for all four, the specialist plan has no headroom on this suite]`.

---

## 4. Is there a TSPLIB structure class absent from the suite?

**Yes — two, and both are large.**

### 4.1 The lattice-aligned / boundary-rich class

`[MEASURED]` on the 50 TSPLIB instances with coordinates and n ≥ 300:

| `align_axis_purity` band | instances |
|---|---|
| < 3 | 9 |
| 3–10 | 4 |
| 10–30 | 8 |
| > 30 | 28 |

37 of 50 have purity > 10, i.e. **most NN edges are axis-aligned**, which is the
signature of `boundary_rich` (§2 C8) — drilling/PCB/VLSI data lays components on
a grid — or of a lattice. By provenance:

| TSPLIB group | n | purity median | `occ_slot_ratio` median |
|---|---|---|---|
| drilling (d*, fl*, u*) | 14 | 49.4 | 0.53 |
| PCB / PLA | 6 | 50.3 | 0.58 |
| random (rl*) | 6 | 59.4 | 0.51 |
| city / geographical | 16 | 34.4 | 0.51 |
| rattled grid (rat*) | 2 | 9.0 | 0.51 |

The harness's grid instances (`g1k`, `g10k`) have purity **4.4–4.7** — they are
"the new laender of Germany"-like jittered grids, not the lattice-aligned
structures that dominate TSPLIB. **The suite's only grid family is in the
lowest band of the distribution TSPLIB actually occupies.**

### 4.2 The low-occupancy / clustered class

`[MEASURED]`: 43 of 50 TSPLIB instances at n ≥ 300 have `occ_slot_ratio` < 0.75,
i.e. they look "clustered" on this feature; only 1 exceeds 0.95. The harness has
5 uniform instances at ≈1.00 and 2 mixed at ≈0.93. So the suite over-represents
the *most dispersed* end of the real distribution.

### 4.3 Classes absent from the suite entirely

| class | in TSPLIB? | in harness? |
|---|---|---|
| elongated / strip (aspect ≥ 8) | **no** — the largest TSPLIB aspect is `ulysses16` at 4.05 and no file exceeds 4.5; the class boundary in §5 is `aspect > 4`, so at most 2 files (`ulysses16/22`, n=16/22) land near it and none is a real strip `[MEASURED]` | **no** |
| corridor | no | **no** |
| two far clusters | no (TSPLIB has no such construction) | **no** |
| hierarchical multi-scale | not observed as such; real TSPLIB instead reads as lattice-aligned (purity > 10 on 51 % of files) | **no** |
| ring / annulus | no | **no** |
| grid-chain (product, known OPT) | `gridchain` is synthetic only; T5-AUX-001 | **no** |

So the suite covers 4 of the 11 classes and **misses every class whose structure
is a decomposition opportunity** (corridor, two-far, hierarchical) plus the
class that dominates TSPLIB's coordinates (lattice-aligned).

---

## 5. Class assignment of the 111 TSPLIB instances

`[MEASURED]`, from `features.json`. Assignment rule (deterministic, no fitted
parameters): C2 if `align_axis_purity > 10` **and** `align_mode_frac > 0.25`;
C8 if `align_axis_purity > 10` otherwise; C4 if `geo_aspect > 4`; C1 if
`occ_slot_ratio < 0.8`; C0 otherwise. The 17 EXPLICIT (matrix-only) files have no
coordinates and are excluded from geometric classes by construction.

Note the rule order: C4 is tested before C1 so that an elongated instance is
labelled C4 even when its occupancy also looks clustered.

| class | instances (of 111) | share | which |
|---|---|---|---|
| C2 lattice | 37 | 33 % | `a280, d1291, d1655, d198, d2103, d493, fl1577, fl3795, p654, pcb1173, pcb3038, pcb442, pla33810, pla7397, pla85900, pr107, pr124, pr136, pr144, pr226, pr2392, pr264, pr299, pr439, pr76, rl11849, rl5915, rl5934, ts225, tsp225, u1060, u1432, u159, u1817, u2152, u2319, u574` |
| C1 clustered | 27 | 24 % | `ali535, att48, att532, brd14051, d15112, d18512, dsj1000, fnl4461, gr137, gr202, gr229, gr431, gr666, kroA100, kroA150, kroA200, kroB100, kroB150, kroB200, kroC100, kroD100, kroE100, nrw1379, rat195, rat575, rat99, usa13509` |
| C4 elongated | 2 | 2 % | `ulysses16, ulysses22` (aspect 4.05, n = 16/22 — *not* a real strip) |
| C8 boundary / lattice-aligned | 20 | 18 % | `berlin52, bier127, burma14, d657, eil76, fl1400, fl417, lin105, lin318, linhp318, pr1002, pr152, rat783, rl1304, rl1323, rl1889, st70, u724, vm1084, vm1748` |
| EXPLICIT, no coordinates | 17 | 15 % | `bayg29, bays29, brazil58, brg180, dantzig42, fri26, gr120, gr17, gr21, gr24, gr48, hk48, pa561, si1032, si175, si535, swiss42` |
| C0 uniform-like | 8 | 7 % | `ch130, ch150, eil101, eil51, gil262, gr96, rd100, rd400` |

Two observations:

* The 57 instances in C2 + C8 (51 %) are all **lattice-aligned**
  (`align_axis_purity > 10`) — the dominant structure of TSPLIB coordinates, and
  the class that the harness's grid family (purity 4.4–4.7) does not represent.
* **No TSPLIB instance is really elongated.** The only two above the
  `aspect > 4` rule are `ulysses16` and `ulysses22` at 4.05 with n = 16 and 22;
  next is `ali535` at 3.20; among the 32 files with `n > 1000` the
  largest is `u1060` at 2.63 (`usa13509` 2.35, `d15112` 1.33, `brd14051` 1.52). So the
  elongated class C4 is effectively empty in TSPLIB *and* in the suite: it is a
  structure the programme has no instance of except the new `strip` generator.
* (`d15112`/`d18512`/`usa13509` are country-wide geographical sets whose
  provenance label says "Drilling"; that is why §1 says the labels are not
  features.)
* The assignment is a **description, not a validated partition**: the rule is a
  documented heuristic with no fitted parameter, and nothing here shows the
  classes predict solver behaviour (§6).

---

## 6. Solver modules expected to be stressed (design only — no LKH run)

`[HYP]`, one falsification condition each. Each is cheap enough for block 2.

| class | modules stressed | falsification |
|---|---|---|
| C0 uniform | `CAND`, `INIT` | If an 8-NN candidate set already contains ≥ 99.9 % of the opt tour edges on u1k/u5k, `CAND` has no headroom here (E4-RK-001 already argues this). |
| C1 clustered | `DECOMP`, `MERGE`, `CAND` | If the excess length over OPT of a fixed LKH run is explained by the k−1 inter-cluster shuttles (long edges are optimal, not errors), `MERGE` is the module to attack. |
| C2 grid | `CAND` (ties), `LOCAL` | If tie-breaking among equal-length candidates changes solution quality by > 0.1 %, ties matter. |
| C3 mixed | `DECOMP` + `SELECT` | If a decomposition tuned on c* instances loses ≥ 2 % on m* instances, `SELECT` is required on structure. |
| C4 strip | `INIT`, `CAND` | If the Fourier/space-filling initial tour is within 1 % of LKH's final on a strip, `INIT` is not the bottleneck. |
| C6/C7 | `DECOMP` (provable cut) | If `cnt_gap2`-guided cut solutions match full LKH within 0.5 % at full budget, decomposition transfers. |
| C9 hierarchical | `COARSE`, `SUBSOLVE` | If solving at 2 levels beats flat solving at equal budget on `hierarchical`, the coarse module has headroom. |
| C10 gridchain | `COMPRESS` (lock safety) | Exact retention is computable; a policy that cannot reach the backbone bound here will not on real instances `[LIT]` T5-AUX-001. |

**Protocol if a later block measures these** (not run here): same harness,
same wall budget, one fresh process per cell, `OMP_NUM_THREADS=1`, dev split
only (`eil101, pr1002, pr2392, pcb3038, fnl4461, u1k, u5k, c1k, c5k, g1k`), and
the frozen test instances excluded.

---

## 7. Constraints honoured

- **No predictive model is fitted on the frozen test instances**
  (`brd14051, u10k, c10k, g10k, m10k, u50k`). They are *measured and reported*
  (a descriptive act, identical to what is done to every other instance); no
  model, threshold or rule in this document was tuned on them.
- **No reference optimum and no optimal tour is used** as a feature, label or
  input. `measure.py` calls `parse_tsplib(path)` without an `optimum` argument;
  `extract.py` never reads a tour. The only ground-truth optimum used anywhere
  is the *analytic* `OPT = 16·s·X` of the grid-chain construction, which is a
  property of the generator, not a TSPLIB value.
- No LKH run was made by this route.
- The memory rule (`n ≤ 5000` for any n×n object) is enforced in code; n = 50 000
  extraction peaks at **348 MB** RSS (`/usr/bin/time -v`).

## 8. Open questions handed to a successor

1. Is `occ_slot_ratio`'s n-dependence fixable (normalise by a matched-n Poisson
   reference rather than a threshold)? That would make it a genuine class-A
   clustered detector at any n.
2. `occ_hole_frac` needs an α-shape (class C) replacement; the grid version does
   not fire at n ≈ 1000.
3. Nothing here shows these classes *predict solver behaviour*. That is the
   only test that makes the taxonomy operational, and it needs LKH runs
   (block 2+).
4. The purity > 10 statistics on TSPLIB are measured with `n ≥ 300` only; below
   that the estimator is noise. Decide a minimum-n rule before using it.
