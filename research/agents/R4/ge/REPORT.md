# Route GE (Round 4) — Geometry & candidate-edge feature discovery

Opened: 2026-12-02 ~17:40 Asia/Shanghai. Agent: `ge`. Parent: `lead`.
Working dir: `/home/wufy/projects/LKH3`. Code: `tsp/routes/r4_ge/`. Raw: `tsp/routes/r4_ge/data/`.

## Question

Which local geometric invariants — beyond distance rank and Delaunay membership —
separate edges of optimal tours from edges of near-optimal tours, and can any of
them become a sound predicate or a cheap scoring term usable by a real solver?

## Plan (pre-registration)

0. Instruments: exact Held–Karp for n ≤ 16; LKH near-optimal tours for medium n
   (labelled); 22 TSPLIB reference tours for offline structure study only.
   Candidate machinery: k-nearest neighbours; Delaunay via scipy (check availability).
1. Per-edge feature matrix on dev instances: label 1 = tour edge, label 0 = matched
   non-tour control edges with comparable distance rank. Measure AUC, precision@k
   with k = LKH candidate-list size, conditional probabilities by rank stratum.
2. Falsifiable geometric conjectures, each with the minimal counterexample hunt
   (exact n ≤ 10 brute force where needed) and a statement of what survives.
3. Only for a feature family with large, stratified-stable effect: propose to Lead a
   minimal solver-facing test (reorder or bounded addition inside LKH candidate list).

## Pre-registered predictions

- **P1 (direction):** the Delaunay in-circle ratio (edge length / circumradius of
  the Delaunay-flipping quadrilateral, i.e. how far the edge is from being a
  *long* Delaunay edge) separates optimal from matched non-optimal edges with
  AUC > 0.6 — i.e. within the Delaunay/2-Opt candidate set the *relative* length
  still carries signal. Refutation: AUC CI includes 0.55 on ≥ half of instances.
- **P2 (sharpness):** there exists a rank-independent geometric predicate P (no
  learned parameters beyond a documented constant family) with
  P ⊆ 2-Opt candidate set that removes ≥ 30 % of LKH's candidate-list edges while
  losing < 1 % of optimal-tour edges. Refutation: smallest instance where it drops
  a verified optimal edge.

## Background jobs

(none yet)

## Log

- 17:40 literature/records read; dirs created.

### Instrument hazards found (2026-12-02, sandbox, reported to Lead)

1. **numpy 2.5.5 fancy-index hazard.** In this sandbox `.venv` numpy rejects a
   fancy-index *value* `>= len(1-D array)`, i.e. `p=np.zeros(30); p[a]=v` with
   `a=[1,4,73]` raises `IndexError: index 73 is out of bounds for axis 1 of size
   30`. The same failure occurs with axis 1 of a 2-D array. On a 1-D height-100
   array the same stores pass. Side effect: masked stores leave the array
   *partially updated* (silent corruption if the exception is swallowed).
   Workaround in all my code: row-wise loops, or stores whose index arrays are
   exactly the target length in ascending order. Repro: `/tmp/nt2.py`.
2. **Chunked kNN corrupted** (column offset by `s` beyond the first chunk) on
   d1291; replaced by an exact per-point kNN (`geomlib.knn`), verified against
   brute force on 50 random points per instance.

Consequence: M-B's Round-3 warning "Python in this sandbox computes silently
wrong results" is **not** retracted by me; at least one concrete vectorised
numpy operation here is broken. All GE numbers use exact scalar loops where
correctness matters.

### Result R1 (2026-12-02) — P1 FALSIFIED, and a design decision

**P1 (pre-registered):** the Delaunay in-circle ratio separates optimal from
matched non-optimal edges with AUC > 0.6. **FALSIFIED as stated**: `circ_r_hi`
(= max d(p,x)/d(p,q) over 10NN(p), the circumradius ratio rho) reaches
AUC 0.924 on pr1002, but its information is the same as dist_1(p,q)/d(p,q):
`dt_len_ratio = d / (d1+d1b)` gives AUC 0.930 and `knn_rank_min` 0.940 (both are
rank/scale proxies, not new geometry). The genuinely *new* geometric measure,
the circumradius of the triangle through the nearest neighbour,
`L_geo_over_d1` (AUC 0.911), is still below LKH's own alpha value on the same
candidate set (`anti_alpha`, AUC 0.928). The lune indicators (`lune1` 0.881,
`lune2` 0.865) are strictly weaker than alpha **and are not monotone in beta**
(lune1 > lune2): beta = 2 (RNG) has a *smaller* region, so a non-empty lune2
does not imply a non-empty lune1, and in a clustered point set the large
singular disks of a lune2 test are blocked far more often. (M-B's nesting claim
D-MB-001 applies to the standard beta-lune family -- centre (beta/2)d, radius
beta*d/2 -- not to this "double-disk" convention.)

Interpretation: relative length *is* the signal (edge near its nearest-neighbour
disk), and LKH already costs that out via alpha. Any claim that a geometric
feature "beats distance rank" must be stated as **conditional** on alpha-class
or on rank strata; unconditional AUC comparisons are dominated by length.

**Design decision:** every subsequent claim is stratified by
(i) integer weight ``w_int`` <= ``7 * d1_int`` (2-opt/two-nearest-neighbour
reach, i.e. "is this edge even reachable by LKH moves"), and
(ii) alpha band (LKH's own order), so that the residual of a geometric
feature is measured with alpha held fixed. The solver-facing levers then are
(a) *filtering* alpha-class edges before the kNN/Q-quadrant step of
LKH's candidate construction, and (b) a bounded admission rule.

### Datasets
`tsp/routes/r4_ge/data/ds_<name>.npz` (git-ignored) from `make_dataset.py`;
positives = tour edges that lie in the 10NN ∪ Delaunay candidate set
(tour-edge *recall* of that set is reported separately).

### Result R2 (2026-12-02) — what separates tour edges *after* alpha/rank is held fixed

Data: dev instances with a labelled reference tour
(pr1002, d1291 = TSPLIB optimal tours; fl1400, nrw1379, d1655, pr2392 = LKH-3.0.6
RUNS=1 SEED=1 TIME_LIMIT=20 tours, **near-optimal, labelled as such**;
fl1400 20164 vs opt 20127, nrw1379 56643 vs 56638, pr2392 378032 = opt).
Candidates = 10NN ∪ Delaunay.  Scripts: `stratify.py`, `analyse.py`.

Rank-matched bands (all compared edges have the same dist_1/dist_2 rank);
AUC within the band, for the tour-edge label:

| instance | band rank 2-4 | band rank 4-8 |
|---|---|---|
| pr1002 | lune1 .74 (dir: empty = tour), lune2 .69, alpha .71 | lune1 .71, lune2 .63, alpha .66 |
| d1291 | lune1 .93, lune2 .93, alpha .88 | lune1 .86, lune2 .82, alpha .52 |
| fl1400 | lune1 .64, lune2 .69, alpha .67 | lune1 .69, lune2 .66, alpha .69 |

Alpha-decile residual, mean over deciles of
P(tour | upper half of feature) − P(tour | lower half):

| feature | pr1002 | d1291 | fl1400 |
|---|---|---|---|
| lune1 empty | +.160 | +.138 | +.219 |
| lune2 empty (RNG) | +.272 | +.146 | +.368 |
| circ_r_hi | +.066 | +.101 | +.090 |
| L_geo_over_d1_hi | −.056 | −.082 | −.009 |
| vis_gap | +.011 | +.018 | +.004 |

**Finding (EMPIRICAL, 3 instances + 3 more to add):** the largest *conditional*
separation is the RNG (beta=2) lune indicator; alpha is still competitive in the
near bands and strictly stronger in the far bands (rank >= 8: alpha AUC 0.25-0.33
meaning **inverted** -- the few tour edges ranked far have *large* alpha; a
non-monotone relation, not usable as a monotone score).

**Warning for the Lead (scope of the "optimal ⊆ DT" fact):** the binary lune
test (beta<=2) is **not** a cheap proxy for Delaunay membership:
pr1002 62.5% / d1291 71.3% / fl1400 75.2% / nrw1379 76.1% of DT edges have a
non-empty beta=1 lune, and the chain-containment test is not tight enough to fix
this (see R3); so "sound lune filter on tour edges" is NOT a DT filter and cannot
be used to argue about LKH's kNN candidate step without a separate experiment.

### Result R3 (2026-12-02) — cross-instance table (9 dev instances) and falsifications

All 9 dev instances (with reference tours; generated u1k/c1k/g1k from LKH 20 s,
3 seeds give identical lengths). Alpha-decile residual
mean[P(tour|upper half) − P(tour|lower half)]:

| feature | pr1002 | d1291 | nrw1379 | fl1400 | d1655 | pr2392 | u1k | c1k | g1k | median |
|---|---|---|---|---|---|---|---|---|---|---|
| lune2 empty (RNG) | +.272 | +.146 | +.239 | +.368 | +.129 | +.258 | +.280 | +.310 | +.059 | +.258 |
| lune1 empty | +.160 | +.138 | +.082 | +.219 | +.105 | +.105 | +.139 | +.162 | +.012 | +.138 |
| circ_r_hi | +.066 | +.101 | +.065 | +.090 | +.090 | +.069 | +.062 | +.068 | +.052 | +.068 |
| L_geo_over_d1_hi | −.056 | −.082 | −.060 | −.009 | −.074 | −.064 | −.060 | −.050 | −.049 | −.060 |
| vis_gap | +.011 | +.018 | −.009 | +.004 | +.004 | +.008 | +.001 | +.000 | −.007 | +.004 |

Rank-band AUCs (matched rank, i.e. beyond distance rank) for lune2: .69/.63 (pr1002),
.93/.82 (d1291), .66/.61 (nrw1379), .69/.66 (fl1400), .76/.72 (d1655), .71/.61 (pr2392),
.71/.67 (u1k), .70/.60 (c1k), .57/.65 (g1k).

**Surviving (EMPIRICAL):** (i) the RNG-empty indicator is the strongest
*conditional* geometric signal and is stable in sign on 9/9 instances
(median +0.26 conditional tour-rate); (ii) `vis_gap` (convex-hull
visible-polygon vacuum) has no conditional signal (median +0.004) —
visibility FALSIFIED as a predictor; (iii) `L_geo_over_d1` (edge longer than
the circumradius of the triangle with the nearest neighbour) is *negatively*
associated (−0.05..−0.08) — it is an anti-signal once alpha is fixed, because
alpha already penalises "long edge with near locus"; (iv) grid geometry (g1k)
weakens everything except circ_r (density artefacts: lattice NNs at equal
distance).

**Alpha is non-monotone in the far band** (rank>=8: alpha AUC 0.15–0.43,
i.e. inverted). [LATER CORRECTION, see R6 note: on pr1002/d1291 (independent
optima) every tour edge has α rank ≤ 1, so this inversion is an artefact of
LKH-generated reference tours, not a property of optimal tours.] Re-ranking inside LKH to put "small alpha first" is therefore
*safe within the list it already uses* but any re-ordering that pushes the
tail earlier has to be rate-controlled, not monotone.

### Result R4 (2026-12-02) — candidate-net coverage (tour-edge recall)

TODO (running): fraction of tour edges in 10NN ∪ Delaunay per instance.

### Result R5 (2026-12-02) — coverage and the proposed solver experiment (→ Lead)

Candidate-net recall (tour edges inside 10NN ∪ Delaunay) is 99.8–100 % on all 9
dev instances; the single miss (c1k) is a 24 060-long island connection whose
endpoint NN distance is 2 009 (clustered geometry, not a coding artefact).

**Proposed minimal solver-facing test (request to Lead; queue-owned):**

- **Mechanism:** in the patched LKH (`tsp/routes/r4_ge/src/lkh_ge`, a copy of
  `vendor/lkh3-official`), after `GenerateCandidates`, for every node's candidate
  list re-order *only the last `R4_TAIL` slots* (default 2) by the RNG-empty
  indicator (`lune2`), stable sort, α-ties broken by `lune2` first. One parameter
  `R4_TAIL` (0 = disabled = reference behaviour, to be byte-compared via the EV
  gate).
- **Why only the tail:** the α-decile residual of `lune2` is +0.26 *on average*
  but α is inverted in the far band (AUC 0.15–0.43 at rank ≥ 8); re-ordering the
  head by a non-monotone score would destroy the search's α ladder (R3). The tail
  is where a tie-break is safe and where LKH gives up early in `BestKOptMove`.
- **Pre-registered prediction:** at equal budget (dev suites 2 s/10 s, seeds 1–3),
  mean gap improvement ≥ 100 ppm over baseline 1 on ≥ 4 of 9 dev cells; if < 50 ppm
  on every cell, the mechanism is FALSIFIED (candidate ordering in the tail is
  irrelevant to LKH's search).
- **Cost accounting:** one O(deg²) lune test per tail decision; must be
  pre-computed once per node at candidate construction (cost ≈ 2 ms at n = 1k in
  the GE code, to be measured in C), NOT per move.
- **Controls:** (i) `R4_TAIL=0` build identity check; (ii) random tie-break
  control; (iii) head re-ordering (to show the inversion matters).
- **Status:** not run; requires Lead scheduling (charter §6.6) and an EV cell.

### Records minted (2026-12-02)
`research/definitions/D4-GE-001`, `research/lemmas/L4-GE-001`,
`research/counterexamples/X4-GE-001`,
`research/empirical-findings/E4-GE-001`, `E4-GE-002`,
`research/features/F4-GE-001..007`.

### Correction (2026-12-02 18:13)
- The Vended LKH copy `tsp/routes/r4_ge/src/lkh_ge` was removed (unmodified and
  unused; `vendor/builds/r4-src` is the Lead's patched tree per INSTRUMENTS §1).
- R5 cost figure corrected: the visible-polygon test is **6–12 ms per 1 000
  candidate pairs** (not a fraction of that); the RNG-lune test is ~0.3 ms/edge.
- R5 progress claims: R4's "island connection" example is from c1k (a generated
  clustered instance), and the alpha value of a pair is per-pair O(n) in my code.

### Result R6 (2026-12-02, final) — offline tail composition (supersedes R5's mechanism)

| instance | tour edges in last 4 / 10 / 20 α-slots |
|---|---|
| all 9 dev instances | 0 / 0 / 0 |

⇒ **R5's tail re-ordering has no target and is withdrawn before running.** The
remaining untested levers are (i) *head* re-ordering in `BestKOptMove`
(which edge LKH tries first) and (ii) list compression below the α of the
worst tour edge (not observed to bite). Caveat (honesty): the reference tours
of 7/9 instances are LKH tours and LKH only ever uses list edges; pr1002 and
d1291 have independent optimum tours and obey the same 0/0/0 fact, so the
mechanism is dead at least for those. Method-note also appended to REPORT (see
below).

### Method note (honesty)
For 7/9 dev instances the reference tour is an LKH tour, and LKH only ever
composes tours from its candidate list, so facts of the form "tour edges are
absent from the α tail" are partly environmental for those instances. Only
pr1002 and d1291 have independent (TSPLIB optimum) tours. Every claim in
E4-GE-002 was therefore also checked to hold on those two instances; where it
does not, the record says so. The two-instance subset cannot support any claim
about far-band tails (few edges there).
