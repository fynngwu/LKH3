# RESEARCH_STATE_ROUND4 — global state of the Round-4 solver-discovery programme

Updated by the Lead. Read by every agent before starting and at every handoff.
A successor must be able to resume from this file plus its own route handoff.

## 0. Current state line

Status: **Round 4 opened 2026-12-02 17:45** — ten independent research routes
dispatched (GE, PR, DU, RK, QV, LS, RE, SD, AT, EV). No Round-4 result exists yet
beyond the evaluation layer. The Round 1–3 baseline (no LKH3-beating result) stands.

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

- **Active-child cap is 8**: SD and AT are written but not yet dispatched. They
  go out in the first free slot. Their prompts are in this file's §8 (verbatim)
  so a successor Lead can dispatch them without re-deriving the question.
- Instrumented LKH is built and verified: see
  `research/solver-discovery/experiments/INSTRUMENTS.md` §6.

## 6. Timeline

- 17:45 dispatch (ten routes). Lead monitors reports and the compute queue,
  opens fusion only after ≥ 2 independent routes report.

## 7. Round-4 log (Lead)

Append one line per significant event, with time (Asia/Shanghai).
