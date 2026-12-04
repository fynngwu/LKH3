# Research index — Round 6 (Cross-domain algorithm mining and transfer), 2026-12-04

Base `bd7257b`. Read `ROUND6_CHARTER.md`, `domains/PRIOR_COVERAGE.md` and
`RESEARCH_STATE_ROUND6.md` first. **No Round-6 result is an equal-budget LKH
comparison**; this block produced a knowledge base, a map and cheap screening
probes. The phase report is [`reports/round6-phase-report.md`](../reports/round6-phase-report.md).

## 1. What changed

Rounds 1–4 improved decision rules inside LKH; Round 5 compressed degrees of
freedom. Both were disciplined and both were mostly negative. Round 6 changed the
question: *which mature algorithm from another field has a mechanism we have
never tried, and what is the cheapest experiment that shows whether it transfers?*

The answer at block 1 is uncomfortable and useful: cross-domain mining is very
good at **closing** lines and **pricing** mechanisms, and bad at **grounding** a
new computational organisation. 182 profiles produced 96 substantially distinct
mechanisms, 21 of them grounded, 9 of those live — and the five modules that would
carry a different organisation (`MERGE`, `COARSE`, `COMPRESS`, `RESTORE`,
`RESTART`) hold 46 candidate slots and 4 grounded records, with `MERGE` at zero.

## 2. How to read this round

- `domains/B*.md` — 12 domain surveys, each with a rejected-candidates section.
- `knowledge/K6-*.md` — 182 technique profiles, 15 mandatory sections.
- `hypotheses/H6-*.md` — 37 falsifiable transfer hypotheses.
- `features/TAXONOMY_ROUND6.md`, `features/TABLE_ROUND6.md` — instance structure
  (44 features, 179 rows).
- `transfer/MATRIX_ROUND6.md` — 16 modules × 12 families, twice (all live;
  grounded only), plus the modules-with-no-grounding finding.
- `transfer/DISTINCT_COUNT.md` — the de-duplication rule and the 96/21/9 counts.
- `transfer/TOP50_ROUND6.md` — the ranked screen and the top 8 with experiments.
- `transfer/HYPOTHESES_ROUND6.md` — consolidated, ranked, abandoned marked.
- `transfer/AUDIT_ROUND6.md` — consistency audit (S2).
- `transfer/PORTFOLIO_ROUND6.md` — specialist-library plan and the selector bound.
- `transfer/PRIORITY_CANONICAL.md` — **the** priority order; per-record fields are
  historical (51/182 disagreed with the charter formula).

## 3. Inventory

| route | domain | K6 | H6 | report |
|---|---|---|---|---|
| B1 | computational geometry | 14 | 3 | `domains/B1-computational-geometry.md` |
| B2 | graph algorithms | 15 | 4 | `domains/B2-graph-algorithms.md` |
| B3 | operations research | 15 | 3 | `domains/B3-operations-research.md` |
| B4 | numerical / multiscale | 15 | 3 | `domains/B4-numerical-multiscale.md` |
| B5 | 3-D graphics | 12 | 3 | `domains/B5-3d-graphics.md` |
| B6 | EDA physical design | 14 | 3 | `domains/B6-EDA-VLSI-physical-design.md` |
| B7 | robotics / path planning | 16 | 3 | `domains/B7-robotics-path-planning.md` |
| B8 | SAT / compilers | 14 | 3 | `domains/B8-sat-compilers.md` |
| B9 | statistical physics | 16 | 3 | `domains/B9-statistical-physics.md` |
| B10 | ML / algorithm selection | 16 | 3 | `domains/B10-ml-algorithm-selection.md` |
| B11 | signal / topology / bioinformatics | 21 | 3 | `domains/B11-signal-topology-bio.md` |
| B12 | HPC / DB / scheduling / open | 14 | 3 | `domains/B12-hpc-db-scheduling.md` |
| S1 | instance structure | 14 F6 | — | `features/TAXONOMY_ROUND6.md` |
| S2 | synthesis | 6 DR6 | — | `transfer/` |
| AUD6 | audit | 1 ledger | — | `audits/AUD-V-6-001-round6-knowledge-block.md` |

Totals: **182 K6, 37 H6, 14 F6, 12 domain reports, 6 synthesis documents, 38 audit
rows (18 PASS / 10 PARTIAL / 8 FAIL / 2 NOT REPRODUCED)**.

## 4. Results by route

| route | headline | records |
|---|---|---|
| **B1** | Candidate-graph **cost** recall measured: Delaunay 0.966 vs KNN-5 0.814 on c1k (edge recall 0.99 in both), so truncation loses 3.4 % of tour *length* on clustered geometry. WSPD gateway graphs hold only 9–33 % of tour edges → demoted from `CAND` to `DECOMP` by measurement. Θ/Yao never beat Delaunay | `K6-B1-004/001`, `tsp/routes/r6_b1/artifacts/RECALL_SUMMARY.md` |
| **B2** | At k=2 the tour-free NN∪FN graph is a **forest** (cycle rank 0, exactly n−1 edges on all three instances) and the tour adds exactly n cycles, so **cycle-space statistics are tour-invariant** — a whole family of "graph signals" is circular by construction. The tour-added graph at n≥532 has cycle rank 1332–2915 and is 2-connected, so Round 5's "no cut vertex" is *typical at scale*, not informative; the tree-count second moment is the only measured tour-sensitive quantity | `K6-B2-001/004`, probe |
| **B3** | **Intermediate maturity does not rescue reduced-cost fixing**: toehold is 2 edges always, coefficient locks 0/n, all n edges dominated under the weakest test | `E6-B3-PROBE`, `K6-B3-015` |
| **B4** | The multigrid analogy survives only as (a) an a-posteriori **budget allocator** and (b) a tour-derived port coarse space; the cluster-reorder move and the scalar contraction hierarchy are dead. T1 contrast (2-opt vs or-opt optima) designed to separate property from law | `K6-B4-001/004`, `H6-B4-001/002` |
| **B5** | Positions: segmentation transfers the **gate family**, not the partition; feature-lock transfers only as a tour-dependent corner veto; BVH transfers the witness gate but not the recall guarantee (RNG tour recall 0.834/0.927/0.958; G₁₀ 0.992/0.994/0.983; confined-tour/OPT 0.790/0.968/0.923); ICP transfers with the transform group replaced by order moves | `K6-B5-001…004/009` |
| **B6** | PathFinder's present penalty is **vacuous on TSP** (every tour meets degree capacity 2); the probe kills the "from-above" direction structurally (0/2046 draws reduce σa, 127/163 reversed pairs do); only the **history** term is new | `K6-B6-001/002/003`, probe |
| **B7** | Dirty region after kick+descent is **0.42 n – 1.0 n** and start-independent → "trial cost ∝ changed region" collapses. The `InBestTour` mask leaves only 0.13–0.60 % of nodes active, so the lever is *not re-deriving* state, not a better mask | `D6-B7-001`, `K6-B7-001` |
| **B8** | A conflict is an edge set no tour below θ contains; the strongest cheap **sound** nogood is the template clause (3 endpoint pairings, exact check) and it fires **0/2 160** times at a mature incumbent. Soft scores are allowed to be wrong; hard exclusions are not | `K6-B8-002/003`, probe |
| **B9** | At n=1000 a double bridge + descent returned to the start tour **0/20** times vs P₀=1.00 at n=8: the small-n migration controls do not extrapolate and must be re-measured at n ≥ 2000 with a zero-gain arm. H6-B9-002 corrected accordingly | `D6-B9-PROBE`, `H6-B9-002` |
| **B10** | Ideal-selector gap **195.9 ppm** vs a non-dominated per-cell seed spread of **371–4 350 ppm** (leading-pair floor 987–2 649 ppm, ratio 0.07–0.20): **selection cannot be validated with the current library**, and no cell contains a comparable one (3 cells, 2 instances, single-seed). Configure LKH instead | `K6-B10-001/011`, `tsp/routes/r6_b10/libsel_bound.py` |
| **B11** | A 19-point partition-resolution sweep chosen by the local estimator picked **teeth 2, the worst** (oracle 19); random Voronoi got 16 → partition quality does not order teeth. Alignment-block crossover never beat best-of-8 random blocks | `H6-B11-003/002`, probes |
| **B12** | k-server potentials give **no admissible** TSP heuristic (amortised, not pointwise; offline k-server is poly); bit-parallel window DP is 5–6 orders off; SoA layout 8.4–15.3 % on one kernel, renumbering 0; portfolio loses k·P(n). Found 6 unassigned fields (RMQ kick selection, streaming edge spectra, versioned subproblem catalogues, MTS master algorithms, mergeable-heap frontiers, TTP analogy) | `K6-B12-001…014` |
| **S1** | 44 features (27 class A), 179-row table in 32 s, u50k peak RSS 349 MB. Harness families separate **ordinally** on class-A features; TSPLIB holds two classes the suite lacks (lattice-aligned 57/94 at purity > 10; sparse/holey 43/50 at n ≥ 300 with occ < 0.75) plus corridor/two-far/hierarchical/ring | `features/TAXONOMY_ROUND6.md` |
| **S2** | 96 distinct mechanisms, 21 grounded, 9 live; matrix shows every module covered but `MERGE` has **0** grounded records; five funded directions | `transfer/*` |
| **AUD6** | 38 rows; found the priority-arithmetic defect, B6's α/present-price error, B9's unsupported inference, B7's oracle-start protocol violation | `audits/AUD-V-6-001-*` |

## 5. The block's five funded directions

Ordered by canonical priority; experiments, controls and kill criteria in
`transfer/TOP50_ROUND6.md` §B and `reports/round6-phase-report.md` §6.

1. **H6-B4-001** a-posteriori estimator as budget allocator (canon 20) — the only
   `BUDGET` mechanism that is neither a schedule nor a restart.
2. **H6-B6-003 + H6-B8-001** persistent history / dynamic activity (19) — the
   most duplicated mechanism in the block, with a built-in π-only control.
3. **H6-B6-002** bottleneck-radius odd-trail rip-up kick (18) — outside the
   even-trail operator class that produced R2's 0 ppm.
4. **H6-B9-003** the null gate (17) — ≤ 5 CPU-min, gates every other predictor.
5. **H6-B10-002** configure LKH, do not select on it (14) — supplies the missing
   best-fixed-config baseline.

Plus one deliberately organisational experiment the scores do not select:
**H6-B5-003** tour alignment as registration, because `MERGE` is the only module
with zero grounded records.

## 6. What failed, and why it matters

- **The ≥100 distinct-mechanism target was not met on a defensible count** (96).
  It is met only by counting 27 regime-only hypotheses as mechanisms, which the
  de-duplication rule forbids.
- **Grounding is 21/182**, and 8 of those 21 are negatives about a precondition.
  The block is a hypothesis map, not a validated library.
- **The scoring formula was applied inconsistently** by the routes (51/182
  headers disagree; three surfaces implied three top-5s). Fixed centrally by
  `scripts/round6_priority.py`; the lesson is that a formula in a charter is not
  a formula in a record unless one script owns it.
- **An integrity alarm was raised and refuted** (`d1291.tour`); the second-party
  rule worked and the alarm cost one instance, not the block.
- **Three routes died at startup** and had to be relaunched; the fix (write each
  file as it is finished) is now in every brief.
- **The organisation gap remains**: after 182 profiles there is no grounded
  merge, coarse, compress or restart mechanism.

## 7. Boundaries

Knowledge, screening probes and cheap gates only. No frozen-test evaluation, no
performance claim, no reference optima as solver input. Reference tours were used
only to *interpret* recall measurements after the fact, and that use is labelled
in the records.
