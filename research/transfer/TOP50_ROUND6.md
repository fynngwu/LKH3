# TOP50_ROUND6 — the screen, and the eight that matter

- **Route:** S2, Round 6 block 1. **Date:** 2026-12-04.
- **Method:** every live K6 record (149) and every H6 (37) was read at index level; the 52
  that appear below were opened in full.
- **Ordering is `canon`, the Lead's canonical charter-§8 score** from
  `research/transfer/PRIORITY_CANONICAL.md` (`scripts/round6_priority.py`), scope excluded,
  recomputed from each record's eight inputs. It supersedes every per-record `priority`
  field and every domain-report ranking column (AUD-V-6-001: 51 of 182 headers disagree
  with the formula; several routes also summed `scope`). `canon+s` is not used. Where a
  route's own ranking differs from `canon`, S2 says so rather than re-deriving.
- **`canon` is a prior, not a decision.** Every position below is either the `canon` order
  or an **override (OV)** with the rule stated and the entry marked. The only override
  rules used:
  * **OV-1 evidence** — a `[MEASURED]` negative or a proof about *the TSP object* makes the
    "gain/cheap" scores misleading (the record cannot deliver on them);
  * **OV-2 prerequisite** — the decisive experiment needs an instrument or patch that does
    not exist, so "cheap" is mis-scored;
  * **OV-3 deskilling** — the entry is an analysis of existing data and needs no solver;
    it is promoted above solver experiments because it is a gate for them.
- **Cheap is not cheap until the instrument exists.** The block's cheapest-looking
  experiments — H6-B4-001, H6-B6-003, H6-B8-001 and their children — *assume rich
  per-trial logs*. The shipped R4 instrument writes only
  `trial,time_s,cost,penalty,improved,prec` (`vendor/builds/r4-src/SRC/FindTour.c:82`,
  header at line 88): **no segment id, no vertices, no node counts**. A replay of those
  logs can compute trial-level statistics but *cannot* compute a per-segment defect score
  or a per-template violation count. There are **1 371** `trials.csv` files on this host
  (git-ignored; the Lead's "25" is one tree's count — both statements are recorded rather
  than reconciled). Every entry whose first experiment is "replay" carries the instrument
  extension as a prerequisite, priced in §A.4, and is ordered below entries that need none.
- `tag` (`LIT` / `DOMAIN` / `MEASURED` / `HYP`, rule in `MATRIX_ROUND6.md` §1) and `xfer`
  (the record's `## 8` verdict) are shown but are not folded into the score.
* **A candidate is admitted** only if all three hold: (a) it is not a restatement of a
  closed line (`PRIOR_COVERAGE.md`), stated with the closed record and the mechanism
  difference; (b) its cheapest decisive experiment is ≤ 1 CPU-hour on dev instances;
  (c) it has a control that can falsify it.
* **Nothing below is a performance claim.** Every "expected gain" is the record's own
  `[HYP]` bracket, quoted.

## A. The 30–50 screen (52 rows, ranked)

A row is **in** the five funded directions when it appears in §B.1 (final set:
H6-B4-001, H6-B6-003, H6-B6-002, H6-B9-003, H6-B10-002). Tier 1 is ordered by `canon`;
tiers 2 and 3 keep their screening order and their `prio` column shows the record's own
`stated` priority (superseded by `canon`, shown for traceability). `M` = module(s).

### A.1 Tier 1 — admitted, cheap (or cheap once instrumented), not a closed line

**Ordered by `canon`** (the Lead's canonical charter-§8 score, `PRIORITY_CANONICAL.md`),
with the three override rules of the header. The S2 execution position is in the `#`
column; §A.4 records every departure from the `canon` order and why. `I` = needs the
per-trial instrument extension (§A.5) before the decisive experiment can run.

| # | record | canon | M | tag | I | mechanism (one line) | expected gain (record's bracket) | cost | not a closed line (closed record → difference) | cheapest decisive experiment |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | H6-B4-001 (K6-B4-001) | 20 | BUDGET | LIT+MEAS | **I** | rank tour segments by an a-posteriori defect, mark the worst θ (Dörfler), spend trials there | 1–4 % fewer trials to equal quality; falsified < 0.5 % | 40 CPU-min **+ 1–2 d instrument** | r1 anytime scheduling (`notes/r1-anytime-scheduling.md`) re-timed a fixed policy → here *where* trials go | concentration test: top decile of segments carries ≥ 40 % of gains (needs segment dump) |
| 2 | H6-B6-003 (K6-B6-003) | 19 | MEMORY PERTURB | DOMAIN | **I** | per-vertex history of violations targets the next kick; **π-only arm** as the baseline signal (not as a "present price", AUD-V-6-001) | 0.3–1.5 % clustered | 60 CPU-min **+ 0.5–1 d instrument** | r2 destroy-and-repair (0 ppm) chose windows → here *which vertices* | 3 arms × 3 dev × 5 seeds × {20, 60} s; refuted if π-only ties |
| 3 | H6-B6-002 | 18 | PERTURB | DOMAIN | — | radius-r bottleneck rip-up with **odd-trail** rejoin | P(return) −0.05…−0.10 | 20–40 CPU-min | r2 windows lie in the even-trail subgroup → an odd-trail repair is outside it | 200 paired kicks vs double bridge at matched moves, c1k/c5k/g1k |
| 4 | H6-B8-002 | 12 | SUBSOLVE BUDGET | LIT | — | band automaton: exact reconnection over port sets within a cost band B | 0–50 ppm + exact local-isolation certificate | ~20 CPU-min | r2 exact windows (0 ppm) are fixed windows → this is exact over *port matchings* with a band, post-kick | B = 0 vs a complete 3-opt scan (must pass `X5-A5-002`) on one small instance |
| 5 | H6-B10-002 (K6-B10-004) | 14 | BUDGET SELECT | DOMAIN | — | SMAC/Optuna racing over LKH parameter sets; delivers the missing best-fixed-config baseline | ≥ 300 ppm on ≥ 3/4 dev | ≈ 1.5 CPU-h | `E4-RK-001` (edge ranking) → parameters of one solver; SELECT (`K6-B10-001`) → instance-level action space | 4 dev × 3 seeds × 10 s, configurator vs default vs 3 fixed configs, val-confirmed |
| 6 | H6-B10-001 (K6-B10-011) | 17 | SELECT CLASSIFY | MEAS | — | the selection gap (196 ppm) is inside the measured floor (371–4350 ppm) | 0 ppm claimable | 25 CPU-min | `E4-RK-001` → instance-level selection | 3 dev × 3 entries × 3 seeds at 10 s; selector admissible iff LOIO − floor ≥ 100 ppm |
| 7 | H6-B9-001 (K6-B9-001) | 15 | GLOBAL RESTART BUDGET | MEAS | — | population annealing: weight the restart stack, resample | var(best-of-10) −5…−20 % | ≤ 40 CPU-min | EAX (`tsp/baselines/eax/`) → variance control, no crossover, O(Rn) memory | R = 8 × 24 trials vs 8×24 independent, u1k/c1k/g1k, 20 paired seeds |
| 8 | H6-B9-003 (K6-B9-005) | 17 | MEMORY BUDGET | LIT | — (trial-level half) | record null models (bag replay, plateau null) as the gate every predictor must pass | 0 (gate) | ≤ 5 CPU-min | nothing closed; it is the *test* for the never-established record law (`T-MF-001`) | re-score one known statistic against the replay null; pass iff p < 0.01 **and** held-out AUC > 0.55 |
| 9 | H6-B12-002 (K6-B12-003) | 14 | BUDGET GLOBAL | HYP | — | UCB over move families at fixed per-family caps | ≥ 50 ppm at 10 s on ≥ 6/10 | 10 CPU-min screen | closed clock-based trial scheduling → the unit is a *family*, not a trial | zero-reward fraction gate on existing trial families |
| 10 | H6-B12-001 (K6-B12-008) | 15 | PERTURB BUDGET | HYP | — | kick sites chosen by RMQ-extreme (longest edges), 3-coordinate description | block-LNS recovery 3.41 % → ≥ 5 % | ≤ 10 CPU-min | H6-B6-002 destroys a *neighbourhood* → this selects a *site*; run head-to-head | 20 paired kicks on existing u5k/c5k artifacts, m = 14 |
| 11 | H6-B11-003 (K6-B11-001) | 7 | DECOMP PERTURB | MEAS | — | teeth test: partition quality is not the lever; the coarse move is inert where the partition is coherent | dispersal (re-scores 3 sibling hypotheses) | 30 CPU-min | `E5-A5-001` (0/17 at n ≤ 10) → explains *why* and tests at n ≥ 101 | k-means-by-loss (teeth 2) vs random Voronoi (16) vs oracle (19) on c1k/c5k |
| 12 | H6-B4-003 (K6-B4-012) | 15 | PERTURB BUDGET | HYP | — | trust region on perturbation strength from predicted/achieved gain | ≥ 0.5 % if corr ≥ 0.2 | 20 CPU-min | closed stall restart → changes strength, not restart or clock | correlate predicted vs achieved trial gain on existing c5k/m5k streams |
| 13 | H6-B4-002 (K6-B4-004) | 11 | COARSE | HYP | — | tour-derived multi-port coarse space | property answer free; T2 up to 0.3 % | 10 + 60 CPU-min | cluster reorder with fixed order (`E5-A5-001`) → ports are re-decided (`T5-A2-002`) | T1: enumerate n = 8–10, port move empty at 2-opt but not at 3-opt? |
| 14 | H6-B10-003 (K6-B10-016) | 15 | CLASSIFY BUDGET | HYP | — | buy cells where leaders are predicted to tie | −40 % runs | 60 CPU-min | `E5-AUX-001` (partition) → this is *cells* | coverage rule on 3 instances vs the one exhaustive 10 s grid |
| 15 | H6-B2-001 (K6-B2-006) | 14 | DECOMP COARSE | DOMAIN | — | Leiden/Louvain at 4 resolutions × 5 seeds as CONTIG generator | lower exact DP loss on ≥ 2/3 | 30 CPU-min | `E5-A5-001` (move) → the referee is the exact DP *loss*, not a move | exact CONTIG DP loss vs the Round-5 geometric partition at equal block count |
| 16 | H6-B1-002 (K6-B1-014) | 11 | LOCAL BUDGET | LIT | — | exact ball enumeration for gain-positive partners outside the k = 5 list | 8–20 % more trials at n ≥ 10k | ≤ 3 CPU-min | random augmentation (closed) → nothing is *added*; a truncated list is replaced by a query (kill if ball ⊂ admission set) | count such partners on u5k/c5k incumbents |
| 17 | H6-B11-001 (K6-B11-018) | 17 | CLASSIFY DECOMP | LIT | — | winding profile about genuine holes beats \|E\| on holey instances | ρ > ρ(\|E\|) | 20 CPU-min | `X5-A5-003` (spectral) → exact integer invariant | construct one 3-hole instance; check w integer and perturbation-stable |
| 18 | H6-B5-003 (K6-B5-004) | 18 | MERGE RESTORE | HYP | — | ICP registration with the transform group replaced by insertion/reversal | better-than-both on ≥ 6/10 pairs | ≈ 1 CPU-h + pairs | `E4-RE-002` (characterises the object); `H6-B11-002` (string version, refuted at n = 101) → coordinate correspondence | 10 same-budget dev pairs, 4 sweeps, equal-update 2-opt control |
| 19 | H6-B8-001 (K6-B8-003) | 14 | MEMORY LOCAL | LIT | **I** | per-template violation count with decay (LBD) as a *soft* pair score | 0.3–2 % fewer evaluations | 20 CPU-min **+ 0.5–1 d instrument** | `E4-RK-001`/`E4-AUX-001` (static) → dynamic and soft; hard clauses already measure vacuous (0/2160) | sign test on per-template logs + one uniform sample |

Every tier-1 entry is admissible on the three criteria; the `#` order is `canon` with the
stated overrides, not the table's row order in earlier drafts.

### A.2 Tier 2 — admitted but dearer, or additive variants (rank 21–35)

| # | record | M | tag | prio | mechanism | expected gain | cost | not a closed line | cheapest decisive experiment |
|---|---|---|---|---|---|---|---|---|---|
| 21 | K6-B1-001 + H6-B1-001 | DECOMP MERGE | LIT | 16/13 | WSPD fair-split tree → one gateway edge per pair → a merge *schedule* ordered by scale | 0.3 % on clustered/mixed | 90 CPU-min | **not** Round-4/5 hierarchical decomposition (boundary cycles): the WSPD pair count bounds the boundary *provably* | E1 structural check: does the pair schedule merge the right blocks on u5k/c5k? |
| 22 | K6-B5-009 | COMPRESS | HYP | 15 | corner-angle / lens-seal feature lock as a never-merge veto | −5…15 % CONTIG loss vs cells | 5 CPU-min | **not** QEM (`D5-A8-001`): a *veto*, not a loss algebra | CONTIG loss with/without corner lock at k = 3 on fl1400/d1291 |
| 23 | K6-B6-001 + H6-B6-001 | GLOBAL | DOMAIN | 13/9 | negotiate the NN **loop count** N2 (the only non-degenerate capacity analogue) | new INIT, no quality bracket | < 30 CPU-min | **not** PathFinder σa (`K6-B6-006`, 0/2046): N2 has no side and no translation issue | construction only, 3 instances, vs NN + 2-opt |
| 24 | K6-B3-001 + H6-B3-003 | DECOMP BUDGET | LIT | 9/11 | evidence-gated kicks: never kick where a cheap witness says the region is tight | 0.1–1 % (unbracketed) | ≈ 10 CPU-min | **not** R1 anytime scheduling: the gate is on *content*, not on the clock | 6-cell paired ablation (3 dev × 2 budgets) with the instrumented binary; report the gate firing rate |
| 25 | K6-B7-013 + H6-B7-003 | SUBSOLVE LOCAL | DOMAIN | 12/13 | exact ≤ 12-node windows anchored at a kick's cut points | 0–100 ppm; 4/8 quality loss recovered | ≤ 20 CPU-min | **not** R2 exact windows (0 ppm at maturity): anchored at *post-kick* cut points, where D6-B7-001 found 9–14 improvable nodes | reuse the D6-B7-001 harness, add the window, 32 seeds |
| 26 | K6-B8-010 + K6-B8-014 | SUBSOLVE MEMORY | LIT | 12/14 | hash-consed dominance memoisation over port states | cost lever on k ≤ 16 | 20 CPU-min | **not** `coarsen.py` (already exact for fixed ports): adds a dominance pruner | count dominance hits per block on 2 dev instances |
| 27 | K6-B9-003 | INIT CAND MEMORY | DOMAIN | 10 | cross-entropy over candidate-edge marginals as a tour *sampler*, not a search | 0–0.5 % init quality | 30 CPU-min | **not** ant-colony/pheromone (rejected in `B9 report §7`): elite-MLE with a sample-size rule | 50 samples at n = 1k vs NN + 2-opt |
| 28 | K6-B10-006 | CLASSIFY SELECT | HYP | 16 | cheap-feature ladder + break-even rule `c_f/T_B ≤ p·δ/β` | decides selectability *before* any run | 0 CPU (analysis) | **not** `E4-RK-001`: features are instance-level | apply to S1's 179-row table and B10's gap |
| 29 | K6-B11-004 + H6-B11-002 | MERGE | DOMAIN | 14 | banded tour-to-tour alignment (Myers) as a merge primitive | 0.3–1 % *if* ≥ 10 blocks | 40 CPU-min | **not** `E4-RE-002`: an operator; measured negative at n = 101 with descent-erasure (4/6) | n ≈ 1 000, matched **accepted** moves, not descent-to-optimum |
| 30 | K6-B11-008 | LOCAL PERTURB | HYP | 16 | breakpoint graph of the tour; compound translocations with a validity graph | 0–0.5 % | 30 CPU-min | **not** 2-opt (it *is* reversal): the new object is the *dependency graph* of simultaneous moves | apply a 3-move compound translocation where 2-opt has none, on 2 dev |
| 31 | K6-B12-012 | CLASSIFY MEMORY | HYP | 15 | streaming heavy hitters over the edge-length spectrum (Misra–Gries) | 1–3 % fewer wasted trials | 20 CPU-min | **not** `F4-GE-*` static edge scores: a *stream* statistic with bounded memory | does the top-k set of long edges predict the next improving cycle? Post-hoc on logs |
| 32 | K6-B3-003 + H6-B3-002 | MEMORY | DOMAIN | 14 | certificate pool: re-test non-binding certificates after each price update | ≥ 5 % survival after 10 trials; ≥ 1 % fewer trials | 1 h | **not** `E6-B3-PROBE`'s fixing: a *pool*, and the survivor set, not the exclusion | survival rate of DR-FUSION certificates after 10 trials, from existing CSV |
| 33 | K6-B12-001 + K6-B12-007 | SUBSOLVE BUDGET | LIT | 15 | costed exactness gate: exact DP only when expected gain > planning cost | cost lever | 10 CPU-min | **not** the `k ≤ 16` constant: turns it into a rule | AUC of cheap-planner disagreement on existing segments |
| 34 | K6-B4-002 | COARSE | LIT | 14 | two-level quality measure (compatible relaxation) as an *instrument* | none directly | 20 CPU-min | **not** the multigrid solver (closed): a measurement | compute the two-level factor for 3 partitions at n = 1k |
| 35 | K6-B2-009 | DECOMP CLASSIFY | HYP | 13 | local-cut lazy walk as a block veto | −2…0 % loss | 15 CPU-min | **not** `X5-A3-002` (local estimators blind): a *veto with a threshold*, not a ranker | does the local cut reproduce the exact CONTIG ordering on 5 blocks? |

### A.3 Tier 3 — worth knowing, not worth CPU this round (rank 36–52)

| # | record | verdict | why not funded |
|---|---|---|---|
| 36 | K6-B1-003 (Hilbert slot index) | HYP | the index is a data structure; with LKH's rotation sets there is no slot table to index |
| 37 | K6-B1-004 recall table | MEAS | it is a *result*, already used as a feature (H6-B1-003 / S1); no further CPU |
| 38 | K6-B2-004 Kirchhoff ball certificate | MEAS | sound, but the probe shows tour leverage ≤ 0.38 %: the certificate ranks everything but the tour |
| 39 | K6-B3-015 + H6-B3-001 (toehold as price) | MEAS | E6-B3-PROBE closed the line: toehold is exactly 2 edges at every maturity; the remaining question is root-vs-tour, a 10-min measurement, not a direction |
| 40 | K6-B5-003 RNG gate | DOMAIN | recall 0.83 on fl1400 kills the container role; survives only as a deletion certificate |
| 41 | K6-B7-004 Hybrid A* shot | DOMAIN | covered by rank 25 (H6-B7-003); the `max`-of-two heuristics do not transfer |
| 42 | K6-B7-002 / H6-B7-002 ε-budget rule | DOMAIN | R1/R4 closed the clock; the ε variant needs a LowerBound parser and a new statistic — gated by rank 9 |
| 43 | K6-B8-005 phase saving | LIT | O(n) bytes and a day's work, but the effect rides entirely on rank 6's sign |
| 44 | K6-B8-006 / H6-B8-003 restart trigger | LIT | gated by rank 9; without a null-passing statistic it is the R1 negative again |
| 45 | K6-B10-012 Hyperband | LIT | the mechanism needs a fidelity axis LKH does not expose |
| 46 | K6-B12-005 SoA layout | MEAS | a kernel win with no proven end-to-end channel (R1 P3: cheaper trials did not buy quality) |
| 47 | K6-B12-004 bit-parallel DP | LIT | 5–6 orders of magnitude off the arithmetic; only the layer sweep survives (memory, not speed) |
| 48 | K6-B12-006 portfolios | MEAS | k·P(n) preprocessing: no process reaches a trial at n = 5k, B = 10 s |
| 49 | K6-B11-009 medial axis | HYP | no licence, no library read, and the S1 taxonomy already gives the structure classes |
| 50 | K6-B1-010 WSPD playlist init | HYP | an INIT with no quality claim; subsumed by rank 21 |
| 51 | K6-B3-014 close-node LNS | HYP | shares rank 7's experiment |
| 52 | K6-B11-002 / K6-B11-021 | LIT/HYP | one-dim persistence has no consumer until a holey family exists (rank 19) |

## A.4 The canonical order, and where S2 overrides it

`canon` for each shortlisted record (from `priority_canonical.json`), the S2 execution
position, and the override rule where they differ.

| `canon` | record | S2 execution position | override | why |
|---|---|---|---|---|
| **20** | K6-B4-001 → H6-B4-001 | 1 | — | agrees; **needs instrument extension** (§A.5) before the experiment |
| **19** | K6-B6-003 → H6-B6-003 | 2 | — | agrees; needs instrument extension |
| **18** | K6-B6-002 → H6-B6-002 | 3 | — | agrees; threshold must be re-measured (A-01) |
| **18** | K6-B5-004 → H6-B5-003 | 19 (queue B.2) | **OV-2** | decisive experiment needs 10 same-budget pairs + equal-update control; `cheap 4` is mis-scored; the sibling string version was refuted at n = 101 |
| **17** | K6-B9-005 → H6-B9-003 | **5** | **OV-3** | promoted: the only *analysis* entry (≤ 5 CPU-min, no solver, no instrument) and it gates the other four; `canon` 17 is the "no own gain" score of a gate |
| **17** | K6-B10-001 / K6-B10-011 → H6-B10-001 | 6 (dispersal pair, B.2) | **OV-1** | its own `[MEASURED]` result is the negative it predicts (196 ppm inside 371–4350 ppm); "gain 3" prices a prize the record argues does not exist |
| **17** | K6-B11-018 → H6-B11-001 | 18 | **OV-2** | needs a holey family the suite lacks (S1: absent) |
| **16** | K6-B8-005 (phase saving) | 43 | **OV-2** | effect rides on H6-B8-001's sign, which needs the instrument |
| **16** | K6-B3-015 → H6-B3-001 | dropped | **OV-1** | `E6-B3-PROBE` measured 0 locks at every maturity |
| **16** | K6-B11-008 | 30 | — | `match 5` optimistic (a move-set change inside the closed 2-opt family) |
| **16** | K6-B10-006 | 28 | — | analysis only (break-even rule), no experiment |
| **16** | K6-B1-001 → H6-B1-001 | 21 | — | agrees |
| **15** | K6-B9-001 → H6-B9-001 | 7 | — | agrees |
| **15** | K6-B7-004 → H6-B7-003 | 25 | **OV-1** | exact windows are closed at maturity (r2, 0 ppm); only the post-kick variant survives, folded into B8-002 |
| **15** | K6-B5-009 | 22 | — | agrees |
| **15** | K6-B4-012 → H6-B4-003 | 13 | — | agrees |
| **15** | K6-B2-004 | 38 | **OV-1** | record's own measurement (tour leverage ≤ 0.38 %) contradicts the ranking use |
| **15** | K6-B12-008 → H6-B12-001 / K6-B12-012 / K6-B12-001 | 10 / 9 / 33 | — | agree |
| **15** | K6-B11-001 → H6-B11-003 | 12 | — | agrees |
| **15** | K6-B10-016 → H6-B10-003 | 15 | — | agrees |
| **15** | K6-B1-003 | 36 | — | a data structure with no consumer in LKH's rotation sets |
| **14** | K6-B8-003 → H6-B8-001 | 20 (with H6-B6-003) | **OV-2** | needs the per-template violation log: instrument first |
| **14** | K6-B8-014, K6-B7-013, K6-B4-002, K6-B3-003, K6-B2-006→H6-B2-001, K6-B12-003→H6-B12-002, K6-B11-004→H6-B11-002, K6-B10-004→H6-B10-002 | 26 / 25 / 34 / 32 / 16 / 10 / 29 / **8** | — | agree |
| **13** | K6-B1-002, K6-B1-010, K6-B2-009, K6-B3-014 | 42–51 | — | agree (analysis/tier-3) |
| **13** | K6-B7-001 → H6-B7-001 | queue B.2 #6 | **OV-2** | patch is the cost; `canon` already scores `cheap 4`, S2 moves it out of the funded five |
| **12** | K6-B8-010 → H6-B8-002 | **4** | **OV-1** | `[LIT]` with an exact-completeness argument and an existing control (complete 3-opt); decidable in 20 CPU-min — `maturity 3, gain 2` understate a decidable entry |
| **11** | K6-B1-014 → H6-B1-002 | 17 | — | agrees |
| **10** | K6-B9-003 | 27 | — | agrees |
| **9** | K6-B3-001 | 24 | — | agrees |

**Net effect of the overrides on the funded five.**

* `canon` top-2 (H6-B4-001 20, H6-B6-003 19) are funded unchanged — **both need the
  instrument extension first** (§A.5), which is the one thing `canon` cannot see.
* `canon` 18 H6-B6-002 is funded unchanged (third).
* `canon` 18 H6-B5-003 is **not** funded: OV-2 (needs same-budget pairs) plus the refuted
  sibling version at n = 101. It is the first item of the long-term queue.
* `canon` 17 H6-B9-003 is funded and promoted to 5th → 4th on OV-3 (it is the gate).
* `canon` 17 H6-B10-001 is **not** funded as a direction: OV-1, because its own measurement
  is the negative it predicts; it stays as one half of the dispersal pair in B.2.
* the slot freed by both is filled by **H6-B8-002** (OV-1, `canon` 12: decidable in 20
  CPU-min with an existing complete-3-opt control) and by **H6-B10-002** (`canon` 14, the
  configurator, which `PORTFOLIO_ROUND6.md` §6 shows dominates the selector and which
  supplies the baseline the repo lacks).

So `canon` orders the funded five as `{1, 2, 3, 7, (14 or 12)}`; S2's final five are
`{H6-B4-001 (canon 1), H6-B6-003 (19), H6-B6-002 (18), H6-B9-003 (17), H6-B10-002 (14)}`
with `H6-B8-002 (12)` as the sixth if CPU allows. **Two positions differ from a pure
`canon` top-5 (H6-B5-003 out, H6-B10-001 out; H6-B9-003 and H6-B10-002 in)**, each with a
stated rule (OV-1, OV-2, OV-3) and none because S2 liked an entry better.

### A.5 Price of the instrument extension (prerequisite for H6-B4-001, H6-B6-003, H6-B8-001)

The shipped instrument emits six columns. Three hypotheses need, respectively:

| hypothesis | fields needed | one-line change in `FindTour.c` | cost |
|---|---|---|---|
| H6-B6-003 (history targeting) | per trial: the vertices in the kicked region and the set of vertices whose tour edges changed | emit the kick's 4 endpoints + changed-vertex count | 0.5 d, no architectural change |
| H6-B8-001 (template activity) | per trial: the list of endpoint pairs that were examined and the ones that improved | one counter per `Candidate[]` hit | 0.5–1 d, touches the hot loop: must be compiled off by default |
| H6-B4-001 (segment defect) | per trial: for each segment (a contiguous tour interval fixed by a partition), its length before and after | offline from a tour dump is impossible at trial rate; needs a segment-length array | 1–2 d, plus a decision on the segment definition (the record leaves it open) |

**Priced plainly:** the three "cheap" experiments need **2–4 engineering days before the
first CPU-second**, and the B4 one additionally needs a segment definition that no record
supplies. That is the real reason the funded bar costs 700–900 CPU-min *plus* instrument
work, and why the two entries that need none (H6-B10-002, H6-B9-003's trial-level half on
existing logs) are ordered high.

## B. The top 8

### B.1 The five the Lead should fund (≈ 150 CPU-min of experiments + 2–4 engineering days of instrument)

#### 1. H6-B4-001 — a-posteriori estimator as budget allocator (K6-B4-001)
**Mechanism.** Compute, per trial, a defect score `η_s` for each tour segment `s` (the
record's version: the excess over the segment's own local optimum, smoothed over the
trial stream). Sort, mark the top θ (Dörfler), and let the next trials' perturbation sites
be drawn from the marked set. Nothing about the move set changes; only the *drawing law*.
**Why it is the top row.** It is the only proposal in 219 records that attacks the `BUDGET`
module — the module charter §0 says is not the bottleneck *as a local rule* — with a
mechanism (marking) that is neither a schedule nor a restart, i.e. it is not the line R1
closed. It is orthogonal to every negative in `PRIOR_COVERAGE.md` by construction: it
claims fewer wasted trials, not a better tour.
**Closed line it is not.** `research/notes/r1-anytime-scheduling.md` (time-budget
scheduling, stall restarts) and `E5-A7-002` (cost-preserving exits). Difference: R1
re-timed a fixed policy; this changes where the policy looks, and it can be checked
*before* any LKH change (concentration test on existing logs).
**Cheapest decisive experiment.** Replay existing per-trial logs (u1k, c1k, c5k are in
`tsp/runs`), compute `η_s` for each trial, and ask whether the top decile of segments
carries ≥ 40 % of subsequent gains. ≤ 10 CPU-min, no solver. **Gate:** if the score is not
concentrated, the direction dies for free.

**But it cannot be replayed from today's logs.** They carry `trial,time_s,cost,penalty,improved,prec`
and nothing about segments or vertices (`FindTour.c:82`). Prerequisite: a per-trial segment
length dump and a *segment definition* (the record leaves the segment undefined — the one
question to settle before coding). Priced in §A.5 at 1–2 days; with no definition the work
is open-ended. An LKH patch and 40 CPU-min follow.
**Risk.** The gain may already be captured by LKH's own segment-walk (the record's own
blocker). If so, the negative is clean and cheap.

#### 2. H6-B6-003 — persistent history for kick targeting, with H6-B8-001 as its second channel (K6-B6-003, K6-B8-003)
**Mechanism.** A per-object accumulator (vertex for EDA, endpoint-pair template for SAT)
incremented when a violation/conflict is observed and decayed every trial; the kick
(B6) or partner order (B8) is drawn in proportion to it. EDA's version is VPR's
`history_pres`; SAT's is VSIDS/LBD.
**Why fund.** It is the single most duplicated mechanism in the block (6 records, 3
routes — `DISTINCT_COUNT.md` §5 rank 1), it is `[DOMAIN]`/`[LIT]` grounded in both its
source fields, and it is the only item with a **built-in falsifying control**: the
π-targeted arm. B6 and B8 already say they share the experiment.
**Closed line it is not.** `E4-RK-001`/`E4-AUX-001` (static candidate admission/ordering)
and `research/notes/r2-block-lns.md` (destroy-and-repair windows). Difference: the
quantity is *dynamic* (updated every trial) and it selects *where to perturb or which
partner to try*, never which edge to admit.
**Cheapest decisive experiment.** 3 arms (uniform, history, π-only) × 3 dev instances
(c1k, c5k, pr2392) × 5 paired seeds × {20 s, 60 s} ≈ 60 CPU-min **after** the instrument
extension (per-trial kicked vertices + changed-vertex set, §A.5, ≈ 0.5–1 day). The B8 half
also needs a per-template violation counter in the hot loop (compiled off by default). Success: history arm
beats π-only by ≥ 0.3 % with sign test p ≤ 0.05, **or** the pair-score AUC ≥ 0.60 in the
B8 half. Refuted if π-only ties.
**Risk.** Median. `C-MF-003` (age is not a state variable) and `T-MF-001` (no record law)
mean the *statistic* may be worthless even if the table is sound; that is why the π-only
arm exists.
**Scope of the funded half.** This entry funds the **B6 half** (vertex history + π-only
arm). The **B8 half** (per-template violation count, H6-B8-001, tier-1 #19) needs a
*second* instrument field set (per-template examination/improvement counters inside the hot
loop, compiled off by default, ≈ 0.5–1 day) and is the sixth item if CPU and engineering
time allow. Funding "one experiment for two routes" is only true once both fields exist;
with today's instrument neither half can run.

#### 3. H6-B6-002 — bottleneck-radius rip-up kick (K6-B6-002)
**Mechanism.** Destroy a radius-r ball around the tour's most forced edge (largest
`α`/tension), rejoin with an odd-trail redirect, descend a matched number of moves.
**Why fund.** Highest priority in the block (20), `[DOMAIN]`-grounded in EDA, and it is
the only kick in the block with a *structural* reason to differ from a double bridge:
B6's probe proves that a fixed-outside window operator (R2's) lies in the even-trail
subgroup, which is exactly why R2 got 0 ppm; an odd-trail repair is outside it.
**Closed line it is not.** `research/notes/r2-block-lns.md` (exact/reopt windows) and the
random double bridge. Difference: the destroy is **odd** (it changes the parity of the
alternating trail) and it is *targeted* by radius, not drawn.
**Cheapest decisive experiment.** 200 paired kicks per instance on c1k/c5k/g1k, descent
matched, control = uniform double bridge; measure P(return) and best-of-200. 20–40
CPU-min, no LKH patch (Python harness). **Success:** P(return) < 0.124 and best-of-200
better on ≥ 2/3.
**Risk.** B9's D6 probe says a double bridge + descent already returns 0/20 at n = 1000,
so P(return) is near zero for *every* operator and the discriminator must be the
*damage size*. That reframing is part of the experiment (record both).

#### 4. H6-B9-003 — the null gate (K6-B9-005)
**Mechanism.** Any new predictor (history count, trust-region gain ratio, RMQ signal,
segment defect) must beat a *record-order null* — bag replay plus the constant-offset /
plateau null of `T-MF-001` — before it may spend trial budget.
**Why fund.** It costs ≤ 5 CPU-min, it is the one item every other PERTURB/MEMORY
hypothesis passes through, and its failure mode is the programme's own history: M-F's
hazard law was never established and three later routes re-proposed predictors on the
non-established law. Funding it converts ranks 1–6 into a *falsifiable ladder* rather than
a set of anecdotes. It pairs naturally with H6-B10-001 (selection gap vs seed floor),
which is the same idea applied to SELECT.
**Closed line it is not.** Nothing is closed for it; it is the *test* for lines that were
never closed.
**Cheapest decisive experiment.** Re-score the one statistic for which both a positive and
a negative have been claimed (the DG branch-crossing label, or the segment defect of entry
1) against the replay null on existing logs. ≤ 5 CPU-min **for trial-level statistics**
(cost trajectory, improved flags — fields the shipped instrument has). The *segment* and
*per-template* statistics need the instrument; the gate can still be installed first, so
that no predictor buys budget before it. **Decision:** any predictor with p ≥ 0.01 or
held-out AUC ≤ 0.55 is removed from block 2's queue.
**Risk.** Low. The only risk is that nobody uses it.

#### 5. H6-B10-002 — configure LKH, do not select on it (K6-B10-004)
**Mechanism.** A model-based configurator (SMAC3 / hyperopt / Optuna, BSD-3/MIT read)
racing LKH parameter sets on dev instances; the deliverable is the best fixed config and
a val confirmation.
**Why fund.** It is the only direction whose expected gain (≥ 300 ppm) is *larger* than
the measured size of the selection prize (196 ppm), it needs no change to `SRC/`, and —
decisively — it supplies the **"best fixed config on dev, confirmed on val" baseline that
per the B10 report the repository does not have**. Every later claim in this programme
that compares a mechanism to "LKH default" is currently comparing it to an unoptimised
straw man; this direction removes that confound for ≤ 1.5 CPU-hours.
**Closed line it is not.** `E4-RK-001` (candidate ranking) and `K6-B10-001` (algorithm
selection over a library): the action space here is parameters of one solver, and the
oracle is instance-level, not per-cell.
**Cheapest decisive experiment.** 4 dev instances (pr2392, pcb3038, fnl4461, u5k) × 3
seeds × 10 s, 40 configs from a fixed grid with racing; report the best-config gap to
default with a val check on att532/vm1084. ≈ 1.5 CPU-h.
**Risk.** Medium: LKH's parameters are `Runs/TIME_LIMIT/CANDIDATE_SET_TYPE/ASPIRE`-level
and may be nearly flat; a flat landscape is itself the deliverable (it then confirms rank 2).

### B.2 The three that are high-value but expensive (long-term queue)

#### 6. H6-B7-001 — persist the incremental-search state across kicks (K6-B7-001)
**Mechanism.** LKH rebuilds `Next`/don't-look state every trial. D* Lite's contribution is
not its priority queue but its *consistency classification*: a state touched by a kick is
marked inconsistent and only the inconsistent set is repaired. The transfer is to persist
the end-of-trial don't-look bits and to repair only the kick's dirty set.
**Why expensive.** It requires a patch to `LinKernighan.c` and `Segment.h`-adjacent code,
per-trial counters, a rebuild path, and 72 LKH runs; the probe (D6-B7-001, a record that
**does not exist in the repository** — see audit) shows the dirty region after kick +
30-move descent is 0.42n–1.0n, so the *saving* cannot come from the tiny dirty set; it must
come from not re-deriving near-total masks (0.13–0.60 % of nodes left active).
**Closed line it is not.** `research/notes/r1-anytime-scheduling.md` (stall restart, time
scheduling). Difference: no restart, no clock; the state is *carried*, and the measured
quantity is node examinations per trial, not trials per second.
**Cheapest decisive experiment.** Already specified by the record: 6 dev instances × 2
budgets × 3 seeds × 2 arms = 72 runs ≈ 45–60 CPU-min **plus** the patch (untimed but the
real cost).
**Why it is worth the queue.** It is the only lever in the block that attacks the
per-trial cost of LKH itself (8–13 ms at n ≈ 2.4k) rather than a decision inside it — the
one channel the round has never opened.

#### 7. H6-B5-003 — tour alignment as registration (K6-B5-004)
**Mechanism.** Treat two tours as two point sets with a correspondence given by
"nearest partner by continuation"; iterate: build correspondence → price insertions →
apply the best ones → repeat ≤ 4 sweeps. The transform group is insertion/reversal, which
is closed-form, and the per-move cost is O(|B|).
**Why expensive.** It needs a *pair* of same-budget tours for every dev instance (10 pairs
× 4 sweeps × descent), a control that is itself an equal-update 2-opt loop, and B11's
evidence that the related string-alignment version lost to best-of-8 random blocks at
n = 101 — so the burden of proof is high and the regime (n ≈ 1k, matched accepted moves)
is where the previous probe was weakest.
**Closed line it is not.** `E4-RE-002` (which characterises the difference object, not an
operator) and `H6-B11-002` (string alignment). The distinction from the latter is the
*correspondence*: coordinate-based nearest partner, not banded DP.
**Cheapest decisive experiment.** 10 same-budget pairs on d1291/fl1400, 4 ICP sweeps, the
control being an equal-update 2-opt loop (not descent-to-optimum — B11's probe flaw).
≈ 1 CPU-h.
**Why it is the right MERGE bet.** `MERGE` is the only module with zero grounded records;
this is its best-evidenced occupant, and its failure would close alignment as a family
(both versions).

#### 8. H6-B10-001 + H6-B11-003 jointly — the two "dispersal" negatives
**Mechanism.** Two cheap-to-run, expensive-to-*believe* results: (i) the selection gap is
below the seed floor; (ii) partition quality is not the lever, the coarse move is inert
where the partition is coherent. Both are already partly measured; both require a
careful statistical design (seed floor, teeth test) to be believed rather than asserted.
**Why expensive.** They need many pairs/cells, and they *contradict the framing* of
several other nominations (rank 18, rank 21, rank 22). Funding them means being willing
to lose those.
**Closed line they are not.** They are not closed lines; they are the *reason* three
sibling lines should be re-scored.
**Cheapest decisive experiment.** (i) 3 dev × 3 entries × 3 seeds at 10 s, LOIO − floor ≥ 100
ppm test, 25 CPU-min; (ii) the teeth test on c1k/c5k with matched block counts, 30
CPU-min.
**Why they belong in the top 8.** A programme that has not beaten LKH in five rounds
should spend two hours killing its own plausible-sounding plan before spending 20 funding
it. These are the cheapest decisions in the file.

## C. Where the five funded directions come from, and what they are not

| funded | route(s) behind it | module | is it "a different organisation of computation"? |
|---|---|---|---|
| 1 | B4 (+B6-010) | BUDGET | yes in the only sense measurable here: *where* trials go, not *which rule* they use |
| 2 | B6 + B8 | MEMORY/PERTURB | no — it is a state variable on top of the existing search |
| 3 | B6 | PERTURB | partly — an odd-trail destroy is outside R2's window operator class |
| 4 | B9 + B10 | BUDGET/MEMORY | no — it is a gate, not a mechanism |
| 5 | B10 | BUDGET/SELECT | yes — it changes the *solver instance* rather than a rule inside it |

**Honest verdict.** This is a coherent top-5: each member is admitted by all three
criteria, each names a closed line it is not, and four of the five have a decisive
experiment under one CPU-hour. It is *not* the charter's hoped-for "different
computational organisation": no funded direction is in `MERGE`, `COARSE`, `COMPRESS` or
`RESTART`, because none of those modules produced a grounded mechanism
(`MATRIX_ROUND6.md` §4). The two candidates that would qualify (H6-B5-003 and H6-B1-001)
are in the long-term queue at 1–1.5 CPU-hours each *plus* implementation.

**Did any route fail?** On deliverables, no: all 12 delivered their counts, and ten
delivered a probe summary (B4's probe returned nothing and is documented as such in its
REPORT §5; B3's probe measured a *negative* that closed its own route's main line; B1
records a confounded admission sweep that it correctly declines to use). On *function*,
two routes did not produce anything block 2 can use in their own module: **B2** (its four
hypotheses are either `[HYP]` against a measured zero, or block-2-only predictor
questions) and **B4** (its own probe never produced a number, so its top nomination rests
on the literature). What failed globally is the *grounding* half of the block: 12 routes
were each allowed one ≤ 2-minute probe, and nine spent it on a precondition rather than on
a mechanism. That is why the funded set is a set of measurements and not of solver
changes.
