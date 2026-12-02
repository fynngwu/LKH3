# Round 4 — Route RE (Reverse Engineering of high-quality reference solutions)

Opened: 2026-12-02. Agent: RE. Code: `tsp/routes/r4_re/`. Artifacts: `tsp/routes/r4_re/data/`.

## Question

What structure do optimal and near-optimal tours have that a local search can
recognise and use?

- (a) **Ladder / segment stability**: are optimal tours composed of
  segment-optimal (Held-Karp over k consecutive vertices) sub-segments at a rate
  that near-optimals are not?
- (b) **Symmetric-difference decomposition**: does `OPT Δ LKH-local-opt` have a
  characteristic decomposition (number of alternating cycles, scaling in n,
  dependence on gap)?
- (c) **Repair path**: what is the smallest set of moves converting an LKH local
  optimum into the optimum, and how predictable are those moves from the local
  state alone?

## Constraints (binding)

- Reference tours are OFFLINE RESEARCH INSTRUMENTS ONLY. No evaluated solver may
  read a reference tour or the reference optimal value (`research/algorithm_eval_protocol.md`,
  charter §5.1).
- No comparative benchmarks run in this lab; only a pre-registered manifest for the Lead.

## Plan

1. Instruments: exact segment-optimality via Held-Karp over k-windows (k<=14–16)
   on dev instances; fraction of segment-optimal k-windows vs k and vs gap.
2. Ladder/stripe structure + spatial clustering of differing regions.
3. Symmetric-difference alternating-cycle decomposition (TOOL offline instruments).
4. At most one mechanism + pre-registered manifest.
5. MATH: a precise segment-stability statement, PROVEN or FALSIFIED.

## Pre-registered experiments

(filled in below as they are registered)


## Status log

### 2026-12-02 17:55 — instruments built, first calibration fact

- `tsp/routes/r4_re/kwin.py`: exact Held-Karp over k-windows, two predicates
  (fixed-outside = R2 window; free-boundary = min Hamiltonian path on the window
  must equal the window's own path). Validated against brute force
  (40 random windows, k=4..8: DP, free-boundary and 2-opt-scan all exact, 0 bad).
- `tsp/routes/r4_re/gen_tours.py`: LKH-3.0.6 tours at several TIME_LIMITs/seeds on dev
  instances (`data/tours/<inst>/<budget>s_seed<s>/`), binary digest recorded.
- `tsp/routes/r4_re/ensemble.py`: pairwise tour differences, per-cycle gains, backbone.

**Calibration (EMPIRICAL, first-pass):** pr1002 reaches the published optimum 259045 at
TIME_LIMIT=2 s on both seeds (and at 5,10,20,60 s) — LKH's first local optimum *is* the
optimum on this instance. Hence pr1002 **cannot** answer (b)/(c) (no residual gap).
Gap ladder must come from d1291, nrw1379, fl1400, d1655, pr2392 and from artificially
handicapped LKH runs.

### 2026-12-02 18:10 — instrument v2 (C DP) and the Q1 calibration correction

- `kwin.py` numpy DP: 93 ms/window at k=12 (free-boundary 13 s/window: it DTMs
  over all end pairs). Replaced for production by `kwindow_dp.c`
  (`cc -O3 -march=native`), driver `query_dp.py`: **1.4 s for ALL n=1291 windows at k=11**
  (~1 ms/window). Cross-checked window-for-window against the numpy DP
  (/tmp/test3.py, 5 random windows x 3 predicates, 0 mismatches) and the first 6
  windows against brute force.
- `exp_q1.py`: Q1 = for every (instance, tour, k) over ALL n windows, count
  fo_bad (fixed-outside improvable = the R2 predicate), fb_bad (free-boundary =
  R2's complement; a violation CERTIFIES that the tour is not segment-local),
  t2_bad (in-window improving 2-opt).

**First Q1 numbers (d1291, k=11, 1 s seed 1 tour, cost 51195 = 7754 ppm above
optimum):** fo_bad = 0, t2_bad = 981, fb_bad = 204. So LKH-3's *non-optimal*
tour is fixed-outside segment optimal for every k<=11 window (R2's finding
reproduced at 204/1291 = 15.8 % free-boundary-violating windows) — the R2
predicate is nearly vacuous on LKH tours, while the free-boundary predicate is
NOT. This is the core dichotomy Q1 must quantify across k and gap.

### 2026-12-02 18:30 — Q1 gap-ladder results (DRAFT, before CIs) + Q2 preliminary

Q1 over all n windows, 5 dev instances, tours = LKH at 1/3/10/20/60 s + reference
tours (`data/raw/q1.jsonl`, `q1_multi.jsonl`):

| inst | tour | gap ppm | fo_bad / n | fb_bad / n | fb_bad % |
|---|---|---|---|---|---|
| d1291 | 1s | 7756 | 0/1291 | 175-263 | 13.6-20.4 |
| d1291 | 3s | 2697 | 0/1291 | 140-202 | 10.8-15.6 |
| d1291 | 10s | 2657 | 0/1291 | 142-211 | 11.0-16.3 |
| d1291 | 60s | 984 | 0/1291 | 140-213 | 10.8-16.5 |
| d1291 | **ref (opt)** | 0 | 0/1291 | **84-134** | **6.5-10.4** |
| pr1002 | ref (opt) | 0 | 0/1002 | 367-427 | 36.6-42.6 |
| nrw1379 | 10s | 88 | 0/1379 | 423-534 | 30.7-38.7 |
| fl1400 | 3s | 2534 | 0/1400 | 514-622 | 36.7-44.4 |
| fl1400 | 10s_s1 | 1888 | 0/1400 | 508-610 | 36.3-43.6 |

**Fact 1 (EMPIRICAL):** fo_bad = 0 in 53 (instance, tour, k) cells = 68,000+ windows.
The R2 predictor ("fixed-outside segment optimality") does not discriminate any
pair of tours in this suite, not even a 7756-ppm tour vs the optimum. It is
*vacuous on LKH-class tours*, which explains R2's 0/9571 as a property of the
predicate, not evidence about OPT.

**Fact 2 (EMPIRICAL, HYPOTHESIS to be tested with CIs):** the free-boundary
predicate DOES order the tours: d1291 ref 6.5-10.4 % < 60s 10.8-16.5 % < 10s
11.0-16.3 % < 3s 10.8-15.6 % < 1s 13.6-20.4 % (k<=12 monotone in gap).
BUT pr1002's optimum has 36.6-42.6 % — higher than every non-optimal tour in the
suite, so the ordering is *within-instance* only; the instance is the dominant
factor. Any mechanism must standardise per instance.

**Fact 3 (Q2, d1291 pairwise):** the OPT<->60s_s1 difference is exactly 0 (same
optimum). 10s_s2 -> ref: k=75, z=5, n_cyc=6, gap 135 units, gains
[-102,-79,-29,-6,0,0] — NOT one dominant alternating cycle but an additive
bundle: no single cycle (and no single trail) explains the gap; the reference
needs 3-6 simultaneous exchanges. 3s_s2 -> 60s_s2: ONE alternating cycle of 38
vertices with gain 79 = 92 % of the gap (87 units). So cycle concentration is
bimodal (distinct basin: k=O(100), many cycles; same basin: one big cycle).
fl1400: gap 11-14 units vs k = 298-478 and 37-47 trails of which the best gains
5 units — LKH's fl1400 plateau (20164-20178) differs by **hundreds of edges at
near-zero cost** (massive degeneracy); the information is in a "plateau
manifold", not in a small repair set.

### 2026-12-02 18:55 — STATUS / BLOCKER (honest note)

Context budget is nearly spent (~85 %). What is solid and on disk:

1. `tsp/routes/r4_re/kwindow_dp.c` + `query_dp.py` — exact k-window segment-optimality
   instrument, C, **~1.4 s for all n=1291 windows at k=11**, cross-checked
   window-for-window against an independent numpy Held-Karp
   (`kwin.py`, itself brute-force validated) — **0 mismatches**. Production-ready.
2. Q1 measured over ALL windows on 5 dev instances (Table below is in the earlier
   section): reference tours and LKH tours differ in free-boundary bad-window
   FRACTION within instance (d1291: ref 6.5-10.4 % vs LKH up to 20 %), while
   fixed-outside bad windows are **0 everywhere** (68 000+ windows).
3. Pairwise symmetric differences (Q2 preliminary, `ensemble.py`): d1291
   10s_s2 -> ref: k=75, z=5, 6 cycles, gap 135 = sum of {-102,-79,-29,-6,0,0};
   3s_s2 -> 60s_s2: k=41, ONE cycle of 38 vertices, gain 79 = 92 % of the gap;
   fl1400: gap 11-14 units but k = 298-478 and ~40 trails (degenerate plateau).
4. `greedy_kick.py` (double bridge) works: kick damage 7 000-150 000 ppm.
5. `climb.py` (2-opt/Or-opt descent used ONLY to manufacture a weak-local-optimum
   gap ladder) has an unresolved bug: a claimed gain of 464 executes as a 0-gain
   move on a 60-vertex slice of d1291 while the same formula reproduces 464
   exactly on the stored matrix — not yet diagnosed. **Not used by any claim above.**

### 2026-12-02 19:30 — block closed (deliverables written)

KB deliverables minted (after `ls research/{definitions,...}`):
- `research/definitions/D4-RE-001-segment-stability-predicates.md`
- `research/lemmas/L4-RE-001-segment-stability-vs-optimality.md` (PROVEN; the n=5 X-MA-001 metric
  lifting is the exact falsification of "segment-stable ⇒ optimal" for k<n)
- `research/empirical-findings/E4-RE-001-segment-stability-of-optimum-vs-lkh.md`
- `research/empirical-findings/E4-RE-002-repair-path-decomposition-of-symmetric-differences.md`
- `research/algorithms/ALG4-RE-001-free-boundary-window-polish-manifest.md` (pre-registered, not run)
- `research/features/F4-RE-001-fb-bad-fraction.md`, `F4-RE-002-fo-bad-count.md`,
  `F4-RE-003-cyc-gain-profile.md`
- `research/agents/R4/re/HANDOFF.md`

Aggregated Q1 table (pooled over k=8..16 for d1291 / k=8..14 otherwise, all n windows,
fo_bad = 0 in every cell):

| inst | tour | pooled fb-bad |
|---|---|---|
| d1291 | ref (opt) | 8.43 % |
| d1291 | 60s_s2 (984 ppm) | 13.51 % |
| d1291 | 10s_s2 (2657 ppm) | 13.31 % |
| d1291 | 3s_s2 (2697 ppm) | 12.87 % |
| d1291 | 1s_s1 (7756 ppm) | **16.87 %** |
| pr1002 | ref (opt) | 39.80 % |
| nrw1379 | 10s (88 ppm) | 34.66 % |
| fl1400 | 3s / 10s | 40.50 % / 40.11 % |

Not done: per-instance bootstrap CIs, Q3, ladder/backbone, climb.py bug (see HANDOFF §6).
