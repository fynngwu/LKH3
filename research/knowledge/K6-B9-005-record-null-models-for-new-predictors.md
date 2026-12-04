# K6-B9-005 — Record theory: the null model every new B9 predictor must pass

- **Domain:** probability / extreme-value statistics of records
- **Route:** B9
- **Owner:** b9-statphys
- **Date:** 2026-12-04
- **Status:** deep-dive
- **Maturity:** research-frontier (machinery exists in-programme; not yet a standing protocol)
- **Modules:** MEMORY, BUDGET
- **Scores:** gain=3 match=5 scope=5 overhead=1 difficulty=2 maturity=4 novelty=3 cheap=5 → priority=12
- **Sources:**
  - local `research/theorems/T-MF-001-tie-and-stopping-aware-record-order-test.md`, `research/lemmas/L-MF-002-iid-strict-records-and-gains.md`, `research/notes/mf-inf.md` — the test, the iid record lemma, and the history of the failed law. Read in this session; **nothing here re-derives them**.
  - local `research/empirical-findings/E-MF-003`, `E-MF-004`, `E-MF-008` — referenced by ID from the disposition headers of `C-MF-002` / `C-MF-003` (headers read in this session); the E-MF files themselves were **not** opened and no number is quoted from them.
  - the probe artifact `tsp/routes/r6_b9/data/probe_d_w.json` — the scale comparison used as this record's worked example, with its AUD-V-6-001 limitation [MEASURED].

## 1. Origin problem and history
The programme's statistical-physics history is a history of predictors that looked significant under the wrong null: a hazard law that pooled censored cells (`E-MF-002`), an age variable whose apparent win vanished or changed sign under a nested comparison (`C-MF-003`, `E-MF-008`), and an overlap concentration that was a sample description, not a support-size statement (`C-MF-002` disposition). `T-MF-001` closed the *record-order* half with an exact tie- and stop-aware test. This record exists because Round 6 produces new predictor claims (DG branch labels, CE-seed quality, PA family sizes, tempering exchange rates) and none of them inherits a null automatically.

## 2. Core mechanism and data structure
*[LIT] for the in-programme pieces (cited, not restated); [HYP] for the template.*
Two null families cover everything B9 proposes:
1. **Bag-replay null (record-order) `[LIT]` T-MF-001.** Given tied scores in time-ordered bags and a known stop rule, condition on each bag and replay it: the first-minimum null is P(L > a) = C(t−a,k)/C(t,k). A new per-trial statistic is significant only if it beats this replay, not a shuffle.
2. **Operator-Pushforward null (transition-kernel), new here.** For an exit operator O, the null is the *distribution of destinations* under the instance family it was claimed for, not a random destination. The concrete instrument that exposed the failure mode: the **constant-offset / plateau null** — add a constant to every distance so that every non-identity 2-opt move has zero gain, then measure whichever "descent" the claim relies on. [MEASURED] On this route's generator the double-bridge return probability is 1.00 at n=8 (4/4 cells) and 0/20 at n=1000 (u1k, c1k) at a fixed 60-move cap; the operator, the seed stream and the generator are the same, only n and the start state differ. **Limitation, after AUD-V-6-001:** this comparison changes two factors at once and adds no offset, so it demonstrates that the kernel is *not scale-free*, not that offsets are the cause; and it compares an exit with the start, not two exits with each other. A null that identifies a cause needs one factor varied (the design H6-B9-002 now specifies). Any claim of the form "operator A is better than B" must therefore report (a) the n at which it was measured, (b) the tie fraction of the move set at that n, (c) the measured pushforward at that n.
Template for a new predictor P (covariate vector x_t at trial t, outcome = improvement at t+1): report (i) the marginal AUC of P; (ii) the AUC conditioned on trial index t (the `C-MF-003` lesson: the age variable was a proxy for t); (iii) the bag-replay null p-value of T-MF-001; (iv) the permutation null with the *same tie classes* preserved; (v) a paired bootstrap over held-out seeds (E-MF-008's unit).

## 3. Why it wins
*[LIT]/[HYP]* A null cannot win a race, but it is the only cheap device that *prevents* a race that cannot be won. In this programme's own history, at least two published directions were lost to null-specification (`E-MF-002`; the age verdict), and at least one Round-5 conclusion (E5-A7-002's operator ordering) reads as a small-n artefact once the constant-offset null is applied [MEASURED], this route's probe. Cost is O(#trials) and no LKH run is needed: it re-scores existing artifacts.

## 4. Complexity
Bag-replay: O(T·log T) per statistic over T trials; the T-MF-001 implementation exists. Constant-offset null: O(n²) per instance to build the offset matrix, then the ordinary descent. Memory: O(T) for a score vector.

## 5. Implementations
- `tsp/routes/mf_info/src/hazard_causal.py` and `round3_exact.py` implement the bag-replay and the exact conditional test (M-F's; cited, not modified). Note the F2 defect list in `mf-inf` as the reason not to write a fourth estimator: five estimator bugs were found by simulation before any claim.
- The plateau/constant-offset null has an implementation in this route's probe (`build_d`, where the box normalisation makes near-ties), but it was run only at n=8 as a side cell, not as an offset arm, so **no offset experiment exists yet**; and **that implementation had two defects before the third run** (`research/routes/B9/NOTES.md`, probe defect log) — a diagonal overwritten to 0, and a position array not repaired after a 2-opt move. Both were caught by a sanity check, not by the null itself. Lesson recorded: a null's implementation needs its own independent check (the probe's "cost of a fixed point must be recomputable from the tour" check).

## 6. Preconditions and known limitations
1. Ties must be *identified*, not broken silently. Integer distances and nint make ties common; the programme's own `TIE_EPS` convention (M-D) is the local standard.
2. The stop rule must be known; wall-clock censoring voids a fixed-T null (`E-MF-002`).
3. Exchangeability must be justified: LKH trials are not exchangeable across a restart, so the bag must be within-run.
4. The null does not test dependence structure (T-MF-001 says so explicitly: no claim for exchangeable-but-dependent trials).

## 7. TSP sub-problem match
MEMORY (what the run remembers), BUDGET (how significance gates spending), and it is the precondition for every LOCAL/PERTURB record in this route. It computes: the p-value under which a new statistic is admitted.

## 8. Transfer: whole algorithm or mechanism only
**Mechanism only** (a protocol). It has no TSP-specific content; that is its point.

## 9. Target instance families
Any; every hypothesis in this route is gated on it.

## 10. Integration with LKH or our stack
A post-processing stage on TRACE_LEVEL=2 logs and on trial-level tour dumps (the instrument of E-MF-003: `MAX_TRIALS` explicit, `STOP_AT_OPTIMUM=NO`, censoring flagged). No LKH change.

## 11. Expected gain and its source
*[HYP]* Direct performance gain 0. Its *value* is decision-theoretic: it kills a false positive before a block of CPU is spent. Quantitatively: of the ≤5 directions block 2 can afford, the null can at most reorder them; it cannot add a direction.

## 12. Expected cost
≤ 5 CPU-min on existing artifacts; zero LKH time.

## 13. Minimal falsifiable experiment
| item | value |
|---|---|
| instances | none new; existing logs (u1k 8 runs, c1k 16, pr2392 16 as in E-MF-003) |
| control | tie-preserving permutation + bag replay |
| treatment | any one Round-6 statistic, e.g. the DG branch label from K6-B9-004 |
| budget | existing artifacts |
| seeds | the existing seeds |
| success threshold | a statistic is admitted only if its p-value under the bag-replay null < 0.01 AND its conditioned AUC (controlling t) > 0.55 |
| cost | ≤ 5 CPU-min |
| artifact | `tsp/routes/r6_b9/null/` |

## 14. Prior TSP attempts
None in this route; the M-F line is the predecessor and is cited by ID. A literature search for "record statistics hazard TSP search" was not run in this session (no arXiv hits were checked); the record claims no literature novelty and only the programme-internal role.

## 15. Risks and kill criteria
1. If every Round-6 statistic fails the null at the < 0.01 threshold, the round's predictors are all noise — that is a *result* to record, not a reason to weaken the threshold after the fact.
2. A null implementation with its own defects (§5) — every new null must carry an independent selftest (as `hazard_causal.py --selftest` does, including its documented RED states).
3. Over-use: applying a constant-offset null to a claim that is *about* offset-dominated instances would invert the conclusion; the null must be applied to the instance family the claim is made on.
