# HANDOFF — M-C (probability & statistics), owner struct-stats

- **Status:** continue
- **Date:** 2026-12-01
- **Notebook:** `research/notes/mc-prob.md` (append-only; R3 wrap-up + M-C program)
- **Code:** `tsp/analysis/struct/` — `tspio.py` (TSPLIB/tour I/O, verified integer
  distances), `graphs.py` (NN ranks, Gabriel/RNG/β-skeleton with no scipy,
  Spearman/AUC), `counterexamples.py` (exact Delaunay graph == empty-circle
  feasibility, HK driver, grid experiments), `hk.c`, `allopt.c` (ALL optimal
  tours), `segdp.c` (exact segment DP), `edge_laws.py`, `local_structure.py`,
  `backbone.py`, `optensemble.py`, `acquire.py`.
- **Raw artifacts:** `/tmp/r3/` — tours `tours/<inst>/seed<k>.tour` (84 verified
  dev tours), `traces/<inst>/seed<k>/solver.log` (12 LKH TRACE_LEVEL=2 runs,
  full per-trial cost sequences — **NOT yet analysed**), `edge_rank_summary.json`,
  `local_structure.json`, `counterexamples_delaunay.json`, `dump/` (LKH Delaunay +
  candidate dumps, partial: only shard-0 instances).
- **Instrumented LKH:** `/tmp/lkhdump/LKH` (copy of vendor source + env-var
  dumps `LKH_DUMP_DT`, `LKH_DUMP_CAND`; vendor tree untouched).
  Binaries `/tmp/r3/bin/{hk,allopt,segdp}`.

## Current math problem
Edge-occurrence probability `p_e = Pr[e ∈ T]`, T uniform on OPT(I), and the
near-optimal analogue from LKH ensembles; dependence structure and multi-optimum
bias; search-process record/hazard laws of LKH multistart trials.

## Established (verified, reproducible)
- Exact Delaunay graph implementation validated 20/20 vs LKH's `delaunay()`.
- `hk.c`, `allopt.c`, `segdp.c` validated vs brute force (n≤8/9, m≤9).
- Counterexample X-MC-001 (optimal tour with non-Delaunay edge); rates by n.
- Near-optimal edge-rank law E-MC-001 (10 dev instances, table + JSON).
- Segment-DP law: 0 improvable windows (m=8/10/12/14) on all converged dev tours.
- Backbone preview: u5k (8 seeds, 90 s) mean pairwise symmetric difference
  273/5000 edges (5.5%), cost spread 0.04%; u1k/c1k 10/10 identical tours;
  eil101 all 10 runs optimal but different optimal tours (symdiff 12.9).

## Unproven conjectures
- C-MC-001: LKH trial record process violates the i.i.d. harmonic law; record
  rate decays much faster than 1/k. Preliminary: u1k seed1, 1000 trials, 2
  records (harmonic expectation H_1000 = 7.49), both in trials 1–2.
- Conjecture (not yet written): fraction of near-optimal tour edges with
  min-NN-rank 0 is instance-independent ≈0.58 (range .564–.591 over 10 dev
  instances incl. grid/clustered).

## Exact proof position
No proofs attempted yet in M-C; all records are definitions/empirical
findings/conjectures. No theorem claimed.

## Known counterexamples / failed methods
- X-MC-001 refutes "optimal tour ⊆ Delaunay/Gabriel/RNG"; violation rate grows
  with n (1.7% at n=8 → 11.3% at n=12), always also non-Gabriel/non-RNG.
- Failed/blocked: exhaustive all-optimal-tour enumeration for grid subsets can
  blow up (counts enormous; use counting-only mode, `allopt.c` CAPCNT/ENUMCAP);
  `optensemble.py` full run timed out in first session (partial progress only).

## Main obstacle
Wall-clock; and the optimal-tour ensemble ground truth is only computable for
n ≲ 14 (allopt cap 400 tours for enumeration). Larger-n `p_e` needs importance
sampling from LKH runs whose sampling bias is unquantified.

## Next concrete math questions (smallest decisive experiment)
1. Parse the 12 TRACE_LEVEL=2 trial sequences: estimate record rate h(k) pooled
   over runs; test harmonic law; quantify front-loading. (10 min, no new runs.)
2. Finish `optensemble.py` run (it works, was killed mid-way): #optima
   distribution, overlap E|T1∩T2| = Σp_e², symmetric-difference cycle lengths
   for n=8..14 families (uniform/clustered/mirror/grid/convex).
3. Fit logistic model p_e ~ (d/nn1, min-rank, Delaunay) on small-n ground truth;
   validate out-of-sample across families; compare to single-optimum indicator.

## Must-read files / IDs
`research/notes/mc-prob.md`; records D-MC-001, E-MC-001, E-MC-002, X-MC-001,
C-MC-001; `tsp/analysis/struct/counterexamples.py` (Delaunay criterion),
`optensemble.py`, `graphs.knn_ranks`. External context: `research/MATHEMATICS_PROGRAM.md`.

## Running experiments / resume instructions
Nothing running at handoff. Resume:
```bash
taskset -c 12 .venv/bin/python tsp/analysis/struct/optensemble.py   # ~1-2 min after fixes
# trial traces already collected:
ls /tmp/r3/traces/*/*/solver.log   # 12 logs, TRACE_LEVEL=2, full trial costs
```
Re-run counterexamples: `.venv/bin/python tsp/analysis/struct/counterexamples.py delaunay`.

---

## Session 2026-12-02 (EXT1-04 block) — interrupted on Lead's stop request

- **Status:** continue (Step 1 of the EXT1-04 plan NOT finished; nothing published).
- **Records written:** none. D-MC-001 rewrite, E-MC-002 demotion of the
  "10/10 identical" claim, E-MC-003 (exact (A) tables) and X-MC-001 literature
  pass are all **outstanding**. `D-MC-001` and `E-MC-002` are unchanged from
  2026-12-01 (still conflating (A)/(B)/(C)/(D)).
- **Code change:** `tsp/analysis/struct/enumtours.c` — `capped` changed from
  `long long` to `int` (it was printed with `%d`; the old binary emitted the
  header with the wrong field count/alignment) and `fflush(stdout)` added after
  the header. Contract detail that bit the first validation pass: **the header
  line is the LAST line of stdout, printed after all tour lines** (the usage
  comment says "line 1" — wrong; fix the comment). Compiles clean with
  `cc -O2 -Wall`.
- **Validation state:** brute-force comparison (n=6..8, 20 instances, eps=0/1/5)
  was written but aborted after a header-parsing error; hand-check on the unit
  square passes (m=3 undirected optimal tours, eps=0/1/2). The exact resume
  script is in `research/notes/mc-prob.md` §8. Do not call the enumerator
  "validated" until that script reports `bad 0`.
- **Next concrete steps (in order):**
  1. Run the §8 validation script; expect `bad 0`.
  2. Step 1: rewrite `D-MC-001` as four measures (A) uniform on OPT, (B) LKH at
     fixed config/budget, (C) single reference tour, (D) empirical over runs,
     each with its own estimator + bias statement + `## Correction history`;
     edit `E-MC-002`'s 10/10-identical claim to (B)/(D).
  3. Step 2: exact (A) for n=6..12, 6 families × ≥3 seeds → `E-MC-003`
     (m, p_e, Σp_e² vs E|T1∩T2| self-check, entropy gap, p_e=0 fractions at
     eps=0/1%/2%).
  4. Step 4: (A)-vs-(B) comparison at n≤12 + literature citations for
     non-Delaunay optimal edges in `X-MC-001`.
- **No background jobs running.**

---

## Session 2026-12-02 (EXT1-04 block, resumed, route-mc)

- **Step 0 DONE — enumerator VALIDATED.**
  `tsp/analysis/struct/enumtours.c` fixed: `m` now reports **undirected** tours
  (`ncnt>>1`; the old code printed 2·m — this was the real cause of the
  unfinished validation, not just the header format). Usage comment corrected
  (header = **LAST** stdout line; keep print after `rec()`). Counter snapshot
  routed through a `static volatile struct snap_s SNAP`.
  Harness `tsp/analysis/struct/enumtours_validate.py`:
  `taskset -c 10 .venv/bin/python tsp/analysis/struct/enumtours_validate.py --nmax 9 --trials 30 --json research/routes/MC/artifacts/enumtours_validate.json`
  → `bad 0 of 90`, unit square OK, `RESULT: PASS`.
  **Correction to the predecessor's hand-check:** the unit square has
  opt=400, **m = 1** (not 3): three undirected tours with costs 400, 482, 482.
- **Step 1 DONE.** `D-MC-001` rewritten as four objects (A) uniform on OPT(I),
  (B) LKH-induced law at fixed config+budget, (C) single reference optimum,
  (D) empirical multi-run law — each with estimator + bias + transfer table +
  `Correction history`. `E-MC-002` demoted: the "10/10 identical tours" claim is
  now explicitly (B)/(D) and is retracted as evidence about (A).
- **Step 2 DONE — `E-MC-003` written** (`research/empirical-findings/E-MC-003-exact-optimal-ensemble.md`).
  Exact (A) for 7 families × n=6..12 × 3 seeds (132 rows), raw JSON in
  `research/routes/MC/artifacts/E3-*.json`. m=1 in 21/21 uniform/convex/circle;
  m>1 only from exact ties: grid m=8, att532 lattice m=2^(n-3) (8..512),
  clustered m≤4 in 10/21.
  **Instrument bugs found and fixed this block (all documented in the record's
  Correction history):** duplicate-orientation emission, invalid `min(t,rev)`
  canonical key, column-major overlap mean, non-edge-level p0 fraction,
  and 3 failed closed forms for the m=2 overlap. `mc_ensemble.py --selftest`
  → `bad 0 of 36`; C cross-check 8/8.
- **Step 3 data collected** (ε=1%,2% bands) — E-MC-004 still to write.
- **Step 4 DONE — `E-MC-005` written** (`research/empirical-findings/E-MC-005-avsb-exact-vs-lkh.md`),
  driver `tsp/analysis/struct/mc_avsb.py`, raw `artifacts/E-MC-005-avsb.json`.
  Against exact (A) on the same integer matrix, 20 independent LKH seeds
  (one process per seed — `RUNS=k` keeps only the best trial, NOT k draws):
  B ⊆ OPT in all 720 runs; att532 lattice hit 8/8, 13/32, 16/128, 19/512 optima
  at n=6,8,10,12 (i.e. up to 96% of (A)-support never sampled); m=1 rows give
  q_e = p_e exactly.
- **Step 4b DONE — `X-MC-001` literature pass**: existence demoted to
  [LITERATURE] (Eppstein–Paterson–Yao DCG 1997; Helsgaun LKH report §4.1
  verified in `vendor/lkh3-official/DOC/LKH_REPORT.pdf`; Delaunay 1934);
  record re-framed as a reproduction + small-n rate measurement;
  `## Correction history` added.

### Open items / next
1. **Correction of record:** the att532-law "m = 2^(n-3)" in E-MC-003 is a
   measurement for that construction only (columns=38, rows=14, odd columns
   offset by 50); do not generalise without proof (M-A).
2. `mc_ensemble.py` corr/phi block still contains a dead `if False` branch in
   `phi_top` — harmless but should be cleaned.
3. Open math: m=2 overlap law (E|T1∩T2| = Σp_e² − |D|/4) is fitted on 6
   instances, NOT proved; m≥3 closure unknown.
4. No background jobs running.
