# M-F handoff — information theory & statistical physics of TSP search

**Start with the [Round 3 handoff](<#round-3-handoff--2026-12-02-asiashanghai-supersedes-the-historical-entry-above>); the entry below is historical and includes withdrawn claims.**

Session 2026-12-01, block 3, owner **route-mf** (permanent M-F owner). Block 2
(`math-inf2`) was stopped mid-block; its work-in-progress estimator was **not**
used. Fresh agent: read this, `REPORT.md`, `research/notes/mf-inf.md` (§block 3),
`research/routes/MF/PARSER-AUDIT.md`, and records **E-MF-002 … E-MF-006,
C-MF-003, D-MF-004** (plus the corrected D-MF-002, C-MF-002, D-MF-001).

## State

The EXT1-06 items (i)–(iv) all have records with measured numbers and CIs.
Nothing in this block is a theorem; everything is numerical with stated scope.

## Durable facts of this block (all re-derivable from the artifacts)

1. **LKH trace structure (E-MF-002).** `TRACE_LEVEL=2`: every trial prints ≥ 1 line with
   an ordinal (`* r:` improving, bare `r:` otherwise) and non-improving trials are printed
   **without** the two-space prefix; the first trial has no ordinal line. `TRACE_LEVEL=1`:
   ordinal only on improving trials. **Acceptance test: `#ordinal lines == Trials.min`**
   (level ≥ 2). Decoder: `src/decode_lkh_trace.py`.
2. `MAX_TRIALS` defaults to `DIMENSION` (`ReadProblem.c:505`); `TIME_LIMIT` is checked
   only between trials ⇒ any cell that "ends at n trials" is at its trial limit, and any
   cell that ends early is time-censored (check `censored`). Set `MAX_TRIALS` explicitly
   and `STOP_AT_OPTIMUM=NO`.
3. **Age is not a state variable** (C-MF-003 refuted; E-MF-003): `w − plaw-P` =
   +0.0158 [+0.0121,+0.0194] (pr2392), +0.00375, +0.0136 nats/trial; `w − t` ≈ 0.
   Index hazard α = 1.46 (pr2392); exponential decay is worse than constant.
4. **Non-parametric hazards overfit** with ~100 events: 10 index bins lose +0.016 nats
   to the constant model on held-out seeds. Use the parametric law or 10× the events.
5. **N_eff is a bounded proxy** (E-MF-004): N_eff ≤ m always, measured 0.25–0.74 m;
   H_marg ≤ 0.57 n log m; gap linear in uncertain edges.
6. **The improvable window is the first 3–17 % of the budget** (E-MF-005): 16/16 pr2392
   and 16/16 c1k runs have no improvement after T/2. The "decay law" is a fit to a
   transient + silent tail.
7. **Elites are information-singular** at these budgets (E-MF-006): d_inf = 0 for all
   delivered u1k/c1k tours; pr2392 within d_inf ≤ 40 of 2392.

## Instrument recipe (copy exactly)

```
RUNS=1, SEED=s, TRACE_LEVEL=2, STOP_AT_OPTIMUM=NO, MAX_TRIALS=<fixed>,
TIME_LIMIT=<generous, >= 2x the expected wall>,
CANDIDATE_SET_TYPE=DELAUNAY, INITIAL_PERIOD=100, MAX_CANDIDATES=5
```
one process, `taskset -c 12`, runner `src/haz2_run.py` (streams per-trial CSV,
resume-safe, flags `censored`), plan `plan_haz3.json` (pr2392 16 seeds T=2392;
c1k 16 seeds T=2000). u1k uses the block-1 logs `haz_u1k` (decoded now with the certified
decoder; 8 seeds T=1000).

## Next concrete steps

1. **Cost-state variable** (successor of age): does `ρ_t` = relative gap to the instance's
   best-known cost pass D-MF-004(b) (beat the trial index on held-out runs)? Needs only
   the stored logs — no new runs. Note E-MF-005: `ρ` is confounded with the window.
2. **Between-instance α law**: pr2392-instrument cells at n = 1000/2000/5000 (TSPLIB
   pr1002/pr2392 + generated u5k) with T fixed; is α(n) or α(family) real?
3. **Mechanism instrumentation**: patch LKH to print the trial's tour hash (or dump the
   tour every trial) so defect/backbone trajectories can be measured instead of the
   run-end only; then M-b (defect saturation) becomes testable.
4. **n ≥ 16 exact ensembles** for E-MF-004 (needs a smarter patch family; the tie-rich
   generator's n = 16 enumeration did not finish in 10 min).

## Must-read

MATHEMATICS_PROGRAM.md §2; REPORT.md; parser audit; this file; the records.

---

## Round 3 handoff — 2026-12-02 Asia/Shanghai (supersedes the historical entry above)

**Status:** audit / continue. **Generation:** independent MF Round 3 → successor. **Last updated:** 2026-12-02 14:54 +08. **Context trigger:** assigned bounded block complete; recovery persisted it. **Base:** `eea38e6eabcbac2f37303d8b8da8bf82fc76e787`.

### Current mathematical problem

Does the order of fixed-horizon trial costs reject the iid model after preserving ties and any reconstructible stopping selection? Does a causal state improve held-out forecasting of the next strict record beyond trial index and observed incumbent?

### Established definitions and results (proofs pending V)

- [D-MF-001](<../../definitions/D-MF-001-improvement-hazard.md>): index, pre-trial age, incumbent and observed risk-set hazard differ. [D-MF-004](<../../definitions/D-MF-004-state-variable-and-record-process.md>): state information is Bayes NLL reduction at a declared sampling law; that is not a fitted-model difference, sufficiency, or a restart effect.
- [D-MF-002](<../../definitions/D-MF-002-ensemble-entropy-overlap.md>), [L-MF-001](<../../lemmas/L-MF-001-occupation-entropy-and-overlap.md>), [E-MF-004](<../../empirical-findings/E-MF-004-marginal-vs-joint-entropy.md>): H_J=joint, H_B=Bernoulli sum, H_O=occupation sum; `log N_O=I(T;U)` for one uniform tour edge U, cap by joint perplexity/support (equality characterization). 111 digests (90 singletons), corrected `N_O/m=.1666457070… .6095068271` in 21 nontrivial rows. Independent `E overlap=Σp²`; off-diagonal mean differs; iid null `2/(n−1)` normalized. Distinct-index and distinct-tour mean are not interchangeable with iid; degeneracy applies only to the chosen law.
- [L-MF-002](<../../lemmas/L-MF-002-iid-strict-records-and-gains.md>): full hazard `F(B−)`, strict tied formula `∫(1−F)^(t−1)dF` and finite geometric-tail examples vs atomless independent `1/t`. `log τ_k/k→1` in probability, no finite unconditional forward mean at deterministic positive a, conditional gains depend on lower-tail exponent and endpoint.
- [T-MF-001](<../../theorems/T-MF-001-tie-and-stopping-aware-record-order-test.md>): uniform multiset order (restricted to compatible prefixes if stop replay is needed); hypergeometric first-minimum tail; independent-run Poisson-binomial count. Naïve shuffle under a bounded iid threshold stop rejects at nominal 1/2 with probability 130/243, vs zero for replay-aware L statistic. All three proofs coded as `proof-attempt`/`proof-sketch` despite written-through derivations; no independent review yet.
- [E-MF-007](<../../empirical-findings/E-MF-007-lkh-trace-contract-reaudit.md>), [E-MF-008](<../../empirical-findings/E-MF-008-heldout-score-and-gain-reaudit.md>): raw parser and forecast audit. Actual `* t:` and two-space flat lines, t=1 present; Round 2's `haz2_run` drops stars. u1k/1: 996 flats+4 stars/1000. Time-capped pcb3038/1: 655 completed/656 summary. Compare full ordinals, running-min flags, end cost, cap, and reason, not just length. NLL signs reverse; actual test split upper halves, not odd. No current result of absence of age information or universal power law. Late-half records 0/16,0/16,1/8; no threshold or backbone inference. Equal reported costs ≠ identical tours (pr2392: 16 edge sets/17 files, pooled tags).

### Unproven conjectures and exact proof position

C-MF-001(a)/(b) prior evidence void; (c) open. C-MF-002 finite edge-set overlap descriptive only; C-MF-003 prior refutation withdrawn. Exact arguments in L-MF-001 (entropy chain rule on uniform edge), L-MF-002 (insertion ranks, finite mixtures, order-statistic limits), T-MF-001 (orbit restriction and counting) are written through; gaps are independent V/literature checks and transfer to solver output. R3's archival tie-null p-values are exploratory, not test results.

### Known failures and main obstacle

Do not use old `haz3_traces.csv` for records, old `hazard_causal2.py` result sign/model labels as supplied, old `entropy_gap_mc` data as occupation proxy, or an unlabeled rank-correlation-on-ties. Outcome-dependent sample selection, missing per-trial tours and possible within-run dependence invalidate the old mechanism interpretations. An iid-ties/finite-support null can front-load events without search dependence, and nonexchangeability does not isolate serial dependence from drift. Conditioning only on wall-limited costs is not replayable in general.

### Next concrete steps / review

1. V: independently rederive entropy equalities/bias, tied and extreme-value scopes, and replay-validity proof, and rerun the exact and portable format checks. MC: use separate Bernoulli `H_B` and occupation `H_O`; repair `m=2` all-positive covariance and mark `1/t` atomless only (also the C-MC-001 conditioning on no events over a prefix containing t=1 is ill-defined). MD: check kick/backbone before proposing a mechanism. R1/R6/Lead: audit specific consumers; no blanket assertion from whitespace alone.
2. Freeze `C_32`, horizon 256 and late-relative-to-ties alternative before opening new n=512 instances. DEV=old archives; VAL=uniform/2-clump instance seeds 3101/3102, 12 new independent runs each; TEST=4101/4102, 16 more each. Stop disabled/no binding wall cap, no reference inputs; freeze seed list, trace-failure rule and level α in advance. Calibrate on iid tied and replayable threshold controls. Exchangeable dependence/all ties not identifiable by this test.
3. On independent holdouts, predeclare nested `t` vs `(t,w)`, and `(t,incumbent)` vs `(t,incumbent,w)` with matched regularization and a causal cost normalization; paired whole-run scores. Freeze first-trial exclusion and never use future best-known or reference data as model/solver inputs. Only afterward assess mechanism instrumentation.

### Must-read, evidence and rerun

[Notebook](<../../notes/mf-inf.md>), [parser correction](<PARSER-AUDIT.md>), and the new records above. [Exact code](<../../../tsp/routes/mf_info/src/round3_exact.py>), [trace code](<../../../tsp/routes/mf_info/src/round3_trace_audit.py>); [exact summary](<../../../tsp/routes/mf_info/data/round3_exact.json>) and [trace summary](<../../../tsp/routes/mf_info/data/round3_trace_audit.json>):

```
taskset -c 12 env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B tsp/routes/mf_info/src/round3_exact.py
taskset -c 12 env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B tsp/routes/mf_info/src/round3_trace_audit.py --archive --probe vendor/lkh3-official/LKH
```

No jobs left. `--archive` needs ignored raw retained logs/tours; no guessing if absent. Default sign audit is portable; `--probe` needs a local build. Use one CPU, limit n/seed/trials; report only compact route-scoped artifacts. Recommendation: audit, then run the frozen split, not more regressions on the same selected archive.

