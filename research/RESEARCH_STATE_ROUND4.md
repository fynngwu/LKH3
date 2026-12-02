# RESEARCH_STATE_ROUND4 — global state of the Round-4 solver-discovery programme

Updated by the Lead. Read by every agent before starting and at every handoff.
A successor must be able to resume from this file plus its own route handoff.

## 0. Current state line

Status: **Round 4 block 1 closed 2026-12-02 18:35** (opened 17:45). Ten routes
dispatched; GE and RK finished their first block, EV is measuring baselines, the
rest are live. Round 1–3 baseline (no LKH3-beating result) still stands, but
block 1 produced the first *measured* equal-budget wins and, more importantly,
closed two research directions with evidence.

**Headline of block 1 (all EMPIRICAL, dev, before EV's interleaved grid):**

1. **The candidate-construction cliff.** LKH's default pipeline runs a Held–Karp
   subgradient ascent before any search: 1.3 s at n≈1.3–2.4k, ~24 s at n=5000
   (`CreateCandidateSet.c:49-63`). Below that cost plus one full orbit, LKH
   writes **no tour at all** (EV's correction: TIME_LIMIT counts from process
   start; the un-interruptible part is the ascent and the first orbit).
2. **A cheap construction wins where the ascent cannot pay.** With
   `CANDIDATE_SET_TYPE=QUADRANT` (ascent skipped, k-d-tree candidates, prep
   0.01–0.06 s): fl1400 @2 s ALPHA 20424 vs QUADRANT 20128 (1.46 % gap); u5k
   @15 s ALPHA DNF vs QUADRANT 5 079 884. At n=2392 α wins above ≈7–8 s because
   α-ordering halves per-trial cost (8–13 ms vs 14–23 ms) — the break-even rule
   in `notes/lead-round4-candidates.md`.
3. **Two structural ceilings found and verified.**
   (a) Candidate *admission* is saturated at k ≥ 5 (94–100 % of the ceiling met
   by plain kNN; E4-AUX-001 independently confirming E4-RK-001). (b) Candidate
   *ordering* inside LKH is at seed-noise level (Lead probe; RK's counting
   argument). Together these close MF-01 as originally framed: no learned
   admission/ranking mechanism can win at k ≥ 5.
4. **One proven impossibility and one stable feature.** No β∈[1,2] single-edge
   lune filter is sound for Euclidean optima (X4-GE-001). The RNG-lune-empty
   indicator carries signal beyond α (+0.258 conditional tour-rate, 9/9 dev
   instances) but costs ~10² ns/edge in C — above the charter's 50 ns bar.

## 1. Budget and environment

- Host: 24 cores, 15 GB RAM with ~1–3 GB free, shared with a Windows VM and
  desktop apps; load average 1.5–8 depending on concurrent agents.
- Heavy compute is scheduled by the Lead on a queue (see charter §6.6); timing
  benchmarks run serially, interleaved, EV-owned.
- Python env: repository `.venv` (numpy, networkx, pytest, and from this round
  xgboost 3.4.1, shap 0.54.1, scikit-learn 1.9.1). Use `.venv/bin/python`.
- Binaries: `vendor/lkh3-official/LKH` (repository reference configuration; NOT
  byte-identical to upstream LKH-3.0.6 — see evaluation gates note). Builds in
  `vendor/builds/{origin,cache,penalty,all,reference}`.

## 2. Inherited facts that change what to research

1. Nothing in Rounds 1–3 beat LKH-3.0.6 at equal budget; the programme is 0-for-3
   on the headline objective. The remaining plausible lever identified by the
   Round-3 Lead is **the C-speed core of LKH itself**, and mathematical candidate
   work inside it. Round 4 therefore requires a *patched-LKH* experimental line
   (instrumentation + mechanism toggles) in addition to offline study.
2. At n≥5k, LKH spends most of a short budget in preprocessing/ascent, and the
   O(n²) candidate-set floor dominates. Time-to-quality is a *legitimate* lever
   (objective (b)) that no previous round attempted with a mechanism.
3. LKH elites are edge-identical for n=1000–2392; ensembles of LKH runs are not a
   substitute for the optimum set; the improvement process stops by T/2 at
   60 s budgets; scheduling/restart on stagnation are falsified at that regime.
4. Small-n LKH runs hit the optimum quickly; differences can only be measured at
   n≳300 with 1–60 s budgets, or by time-to-optimum at n≤200.

## 3. Round-4 research questions (Lead's initial allocation)

| route | question (first block) |
|---|---|
| GE | Which *local geometric invariants* (beyond distance rank and Delaunay membership) separate optimal from near-optimal edges, measured on a reference corpus, and can a pair/path predicate be sound and useful? |
| PR | Conditional probability of an edge given its rank, its neighbours' choices and the instance's point process; calibrated joint models; do single-edge probabilities compose? |
| DU | Exact α-nearness is O(n²·TSTEPS); what is the cheapest α proxy that preserves candidate *ordering*, and does α information predict perturbation success? |
| RK | Build the feature-evolution loop: features → XGBoost ranker → SHAP → next generation; then distil to a formula and test inside a patched LKH candidate-ordering path. |
| QV | Does Q_H(s,a) differ systematically from g(s,a), and are low-gain/high-future moves exploitable? Instrument LKH trials to measure it. |
| LS | State features at 1–60 s in 1k–10k instances that predict which trial will find the best solution; build the *uncontrolled* baseline first; only then test a control. |
| RE | Do optimal tours decompose into k-opt-stable segments more than near-optimals; ladder/stripe structure; convert to a reward in a trial-level mechanism. |
| SD | IPT/GPX2/EIG-based recombination under a *provable* non-negative assembled-cost condition (e.g. candidate-restricted IPT with a bound), evaluated at equal budget. |
| AT | A cheap unbiased component-Shapley estimator; component-level results on the Round-1 baselines; feedback channel to the Lead. |
| EV | Freeze suites; verify all reference data; independent verifier; LKH + EAX baselines; the measurement queue that every comparative claim passes through. |

## 4. Standing negative list (do not re-run)

- Time-budget scheduling of LKH trials (R1) — refuted.
- Exact segment/block local search (R2) — 0 ppm.
- Hierarchical decomposition boundary cycles (R4) — refuted.
- Random candidate augmentation (R6) — no quality gain.
- Stall-triggered restart at 60 s, n≈1k (M-F) — no gain.
- Any comparison that does not interleave A/B on the same host; any number
  measured under different load.

## 5. Open escalations to the Lead

- **Active-child cap is 8.** SD and AT are now dispatched (18:12). GE and RK
  finished block 1; if they are re-launched they must read their own REPORT.md
  plus E4-AUX-001 first.
- **Instrumented LKH**: `vendor/builds/r4-src` (patch 0001 trial traces,
  patch 0002 ascent cap + candidate ordering), identity-verified against the
  reference build. See INSTRUMENTS.md §6–§7.
- **EV correction to the Lead (accepted)**: LKH's TIME_LIMIT is measured from
  process start (`LKHmain.c:20`); the cliff is "budget < preprocessing + one
  full orbit", not "budget < preprocessing".
- **EXPLICIT instances** (pa561, si535, si1032, si175 in the test suite) have no
  usable coordinates: coordinate-based features are invalid there
  (E4-AUX-001 corollary). Any geometry route must state how it handles them.

## 5b. The next big bet (not yet assigned)

At n≈2.4k, ~90 % of a 60 s budget goes into ~5 000 full Lin–Kernighan descents
at 8–13 ms each. Every trial re-descends from a kicked tour instead of repairing
the kicked region. **Perturbation-local repair with persistent don't-look bits**
(kick changes 4 edges; only a bounded region can improve) is the largest untested
lever: a 5× cheaper trial multiplies the effective budget. Falsifiable:
implement in the patched build behind a toggle, measure ms/trial and the
cost-vs-trial curve, then equal-budget comparison. Assign when a slot frees.

## 6. Timeline

- 17:45 dispatch (ten routes). Lead monitors reports and the compute queue,
  opens fusion only after ≥ 2 independent routes report.

## 7. Round-4 log (Lead)

Append one line per significant event, with time (Asia/Shanghai).
