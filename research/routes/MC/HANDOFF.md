# HANDOFF — M-C (probability & statistics), owner struct-stats

> Start at [Mathematics Round 3](#mathematics-round-3--2026-12-02-1452-asiashanghai).
> Earlier blocks preserve history, not current proof or measurement status.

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

---

## Session 2026-12-02 (second block, Lead-directed follow-ups)

### 1. TOOLKIT BUG AUDIT — all pre-2026-12-02 `m` from `enumtours.c` are VOID
The binary printed the **directed** count (2m) in the `m` field. Audit result:
**no other published M-C number used it.** `allopt.c` prints `n_directed_optima`
by its own documented contract, and the only driver that consumed it
(`optensemble.py`) never produced output (`/tmp/r3/optensemble.json` absent);
`hk.c` (used by X-MC-001) returns cost only. Recorded in **D-MC-001** and
**E-MC-003** Correction histories. Action for anyone reviving optensemble.py:
divide by 2.

### 2. L-MC-001 WRITTEN (proved) — and it RETRACTS E-MC-003 statement 4
`research/lemmas/L-MC-001-two-optimum-overlap.md`.
- **Lemma 1:** E|T1∩T2| = Σp_e² for independent T1,T2 ~ (A), **every m**
  (linearity + independence; no edge independence needed). So **(A) can never
  violate the identity**; any measured deviation is an instrument bug.
- **Lemma 2 (m=2):** with c = |T1∩T2|, d = |T1△T2|: c + d/2 = n,
  Σp_e² = c + d/4 = n − d/4, Cov(1_e,1_f) = **+1/4** for e≠f both in D (all one
  sign), 0 otherwise, Σ Cov = 0.
- **RETRACTED:** the Lead's draft (Σp² = n − d/2, overlap = n − d) and my
  published E-MC-003 statement 4 ("overlap = Σp² − |D|/4"). Both are false.
- Verified 8/8 m=2 instances.

### 3. E-MC-006 (m ≥ 3, inclusion–exclusion) + THE BIG CORRECTION
- **`att532` family was COLLINEAR.** `family_coords` built 38×14 and truncated
  with `P[:n]` → for all n ≤ 12 only column 0 survived: n points ON A LINE.
  **21 E-MC-003 rows + 12 E-MC-005 rows are VOID**, quarantined in
  `artifacts/void/`. The "m = 2^(n−3)" law was collinear degeneracy.
  Family replaced by `tie_rich` (square/(d+1)×d/brick patches); verified
  n=6 m=1, n=9 m=8, n=11 m=9, n=12 m∈{1,2}, n=16 m=6.
- **m ≥ 3 answers:** first moment closes trivially (Lemma 1). Second moment
  closes with **pair** co-occurrence: **E[O²] = Σ_{e,f} p_ef²**,
  Var(O) = Σ(p_ef² − p_e² p_f²). p_ef does **not** factor through p_e
  (max |p_ef − p_e p_f| = 0.19–0.22 on every m ≥ 3 instance). m=2 is
  degenerate (one bit), not representative.
- Testbeds: 3×3 grid (n=9, m=8), brick 4×3 (n=12, m=4), 4×4 grid (n=16, m=6).
  **5×5 lattice exceeds enumeration reach — do not retry blindly.**

### 4. E-MC-007 — (A)-support under-sampling, own record, headline REVERSED
The "up to 96 % of (A)-support never sampled" figure is **VOID** (collinear
bug). Corrected 2-D measurement: 20 LKH seeds cover **8/8 (3×3) and 5/6 (4×4)**
= **83–100 %**, with **0** edges having q_e=0 while p_e>0. The real, usable
finding is the *mechanism*: (B) is deterministic per seed (one tour per seed,
identical across instance seeds), so D has only min(k, |supp B|) atoms and
coverage plateaus — the shape of the claim survives, the magnitude does not.

### Next
1. E-MC-006 open item 1: a genuinely 2-D family with m ≫ 20 at enumerable n —
   this is the blocker for both m≥3 statistics and the E-MC-007 plateau test.
2. `mc_avsb.py` should report support size |supp(B)| directly.
3. No background jobs running.

---

## Mathematics Round 3 — 2026-12-02 14:52 (Asia/Shanghai)

**Status:** continue / V audit  
**Generation:** fresh MC agent-7 → successor  
**Context trigger:** bounded Round 3 work block completed; earlier sections are historical.

### Current mathematical problem

What do low-order edge marginals identify about joint near-optimal tour structure?
Keep the full uniform cost band, finite Boltzmann law, arbitrary band-supported
weights, LKH law, and finite empirical multiset distinct.

### Established definitions and results (pending V where noted)

- [D-MC-002](../../definitions/D-MC-002-band-boltzmann-and-observed-laws.md): fixes
  laws, edge subset probabilities, and iid draw-with-replacement convention.
- [L-MC-002](../../lemmas/L-MC-002-signed-replica-overlap.md) supersedes signed
  clause of [L-MC-001](../../lemmas/L-MC-001-two-optimum-overlap.md). Under
  uniform two-atom support, same/opposite class signs for one-tour $X$ are
  $+1/4,-1/4$, replica $Y$ are $+3/16,-1/16$; zero for constant edges. For iid
  draws $E O=\sum p_e^2$, $\operatorname{Var} O=\sum_{e,f}(p_{ef}^2-p_e^2p_f^2)$,
  summing ordered pairs with diagonal. At $m=2$, variance is $d^2/16$.
  Distinct-only overlap is a different law; $m=1$ distinct mean is undefined.
- [E-MC-008](../../empirical-findings/E-MC-008-round3-overlap-recheck.md) checks
  [E-MC-006](../../empirical-findings/E-MC-006-m3-inclusion-exclusion.md) via
  direct set intersections independent of the moment formula: variances
  $63/64,27/16,308/81$, distinct-edge covariance max on 3×3 is $3/32$ (not $3/16$).
- [L-MC-003](../../lemmas/L-MC-003-exact-collinear-ensemble.md): exact line cut
  decomposition, two increasing paths, $2^{n-3}$ undirected optima and all
  edge marginals. 21 E3 + 12 E5 mislabeled rows stay void as 2-D evidence.
- [T-MC-001](../../theorems/T-MC-001-low-order-ensemble-identifiability.md):
  strict integer metric, $n=3r$, unique optimum, $2^r$-atom full band,
  relative width $1/(3M)$. Full-support parity tilt agrees through order
  $r-1$ but changes the $r$th raw overlap moment by $t^2r!$. Exact first
  marginals identify true uniform full additive sublevels within that class,
  and additive Boltzmann laws within their class on a common support.

### Exact proof position / unproven claims

Written-out arguments for L-MC-002/003 and T-MC-001, no known internal gap
under the stated assumptions; administrative status `proof-attempt` / strength
`proof-sketch`. No proof of planar Euclidean realization, noisy recovery,
support coverage from finite solver seeds, or LKH distributional transfer.
Old [C-MC-001](../../conjectures/C-MC-001-record-law-violation.md) not tested here.

### Known failures and main obstacle

Earlier all-positive D×D covariance, independent-edge variance zero, and
“marginals cannot identify” inference from nonfactorization are withdrawn.
Parity-even versus parity-odd alone is insufficient for overlap (identical
XOR law). Legacy E3 fields compared distinct-only with iid and incorrectly
normalized population phi; code corrected, historical JSON preserved.
[E-MC-007](../../empirical-findings/E-MC-007-support-undersampling.md) grid
8/8 and 5/6 hit numerators are unverified, since active E5 lacks grid-LKH rows;
exact grid optimum denominators do not verify solver observations.

### Next concrete questions and review needed

1. V: independently reproduce signed four-pair table, exhaustive DFS cuts,
   switch proof at $r=2$ and threshold-law identification; verify artifact.
2. M-B/AUX: find a planar three-switch near-optimal product example, or rule
   out the exact six-vertex gadget metric. [T-AUX-001](../../theorems/T-AUX-001-grid-chain-product-ensemble.md)
   is a separate planar optimum product testbed, not an embedding claim here.
3. M-F/F2: preserve occupation vs Bernoulli marginal entropy vs joint entropy;
   missing empirical edge means unobserved. M-D: line lemma counts optimal
   cycles, not attractors under rounding/tolerances. For solver law, require
   traceable seed artifacts and a predeclared dev/val split; exact reference
   information analyst-only.

### Must-read / rerun / resources

Read the Round 3 [notebook entry](../../notes/mc-prob.md) and records above.
[Verifier](../../../tsp/analysis/struct/mc_round3_verify.py),
[artifact](artifacts/round3-mc-exact.json),
[instrument](../../../tsp/analysis/struct/mc_ensemble.py):

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 taskset -c 10 python -B tsp/analysis/struct/mc_round3_verify.py | cmp - research/routes/MC/artifacts/round3-mc-exact.json
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 taskset -c 10 .venv/bin/python -B tsp/analysis/struct/mc_ensemble.py --selftest
```

Deterministic bounded checks ($n\le16$, no seeds for exact replay, 12 trials in
instrument selftest, `bad 0 of 38`). No solver runs, reference inputs, or jobs
left running. No Git add/commit/push by MC. **Recommendation:** audit and carry
forward the parity result; do not sweep more old collinear/lattice rows.
