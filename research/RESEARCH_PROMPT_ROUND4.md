# Round 4 charter — Solver Discovery (LLM feature evolution → real TSP solver)

Date opened: 2026-12-02 17:40 Asia/Shanghai. Base commit: `eea38e6` plus the
Round 2 history. This file is binding for every Round-4 agent, together with
`AGENTS.md` (repository rules) and `research/algorithm_eval_protocol.md`.

## 1. Objective (from the user, Round 4)

Research a TSP solver that reaches or beats LKH3 on TSPLIB benchmarks, meeting at
least one of: (a) better solution quality at equal time budget; (b) shorter time
to equal quality; (c) better aggregate ability across sizes, geometries and
search difficulties. Allowed: improve LKH3, fuse other solvers, invent new
solvers. Research focus is *general* algorithmic innovation (search-space
characterisation, candidate decisions, search strategy, mathematical structure,
learning), not engineering-only wins (compile flags, parallelism, caching,
instance-specific tuning).

Method line of this round: the "Explanation-Guided Evolution of LLM-driven
Feature Engineering" loop (arXiv:2611.41572), transplanted to combinatorial
optimisation:

    mathematical analysis → features with meaning → data from reference
    solutions / search traces → ranking / regression / classification model →
    SHAP contributions, interactions, failure analysis → agent rewrites the
    mathematics → embed in the real solver → end-to-end equal-budget
    experiment → next round.

XGBoost/SHAP are instruments. The deliverable is either a learned model inside a
solver **or** a distilled explicit formula. Prediction metrics are intermediate
evidence only.

## 2. What was already established (do not redo; read before starting)

Read in this order: `research/registry.md`, `research/INDEX-ROUND3.md`,
`research/RESEARCH_STATE_ROUND4.md`, `research/METHOD_REGISTRY_ROUND4.md`,
`research/solver-discovery/INDEX.md`, then your own route handoff.

Facts inherited from Rounds 1–3 (evidence grade in brackets):

- [EMPIRICAL] Genuinely beating LKH-3.0.6 was **never achieved** in Rounds 1–3.
  R1 scheduling "buys quality": refuted. R2 exact block LNS: 0 ppm on 9,571
  windows. R4 decomposition: boundary hypothesis refuted. R6 candidate injection:
  instrument only. Zero *certified* optimal-tour edges are non-Delaunay in all
  studied instances (X-MC-001 was a mis-statement and is retracted — check the
  record's correction history).
- [EMPIRICAL] For large TSP, LKH time is dominated by preprocessing/ascent
  (95–97 % of prep in R6 measurements); at n≥5k candidate-set construction has
  an O(n²) floor. ⇒ A quality advantage for medium n will come from *search*
  (trials), not from the first local optimum; time-to-quality at n≥5k can be won
  by cheaper preprocessing.
- [EMPIRICAL] LKH elites at n=1000–2392 are edge-identical (d_inf = 0 in 33 runs);
  budget-aware anytime scheduling gave no quality gain (R1).
- [PROVEN/formal, see audits] T-MB-005 proper crossings always strictly improvable;
  β-lune soundness at β ≤ √2 (T-MB-002, proof-attack: check audit status);
  L-MA-003 exact minimal n for 2-opt/3-opt/CE-local non-optimality (n=5/6/5 metric);
  T-ME-003 fixed-price joint forcing supermodularity; X-AUX-001 price re-
  optimisation destroys monotonicity; T-MG2-002 degree-2 LP dual view; L-MF-002
  record-process gains. Read each record's Status and Review field — many are
  `unreviewed`.
- [EMPIRICAL] Meta-heuristic landscape facts: LKH improvement stops by T/2 in
  every measured run (M-b/M-c refuted, M-a record process survives). This
  *refutes* "stall detection then restart" as a quality lever at those budgets;
  do not repeat it without new mechanism.

## 3. Evidence grades (mandatory tag on every claim)

HYPOTHESIS · PROVEN (with complete proof) · EMPIRICAL (experiment + artifact) ·
FALSIFIED (counterexample/experiment) · REPLICATED (independent reproduction by a
second agent or the V lab). A prediction metric (AUC, recall, SHAP) is never
EMPIRICAL evidence for a solver claim.

## 4. Directory layout

Repository-wide knowledge (IDs `R4-*`) stays in the Round-1..3 KB:

    research/definitions/       D4-<ROUTE>-<NNN>
    research/lemmas/            L4-<ROUTE>-<NNN>   (L4-GE-, L4-DU-, L4-LS-, ...)
    research/theorems/          T4-<ROUTE>-<NNN>
    research/counterexamples/   X4-<ROUTE>-<NNN>
    research/empirical-findings/E4-<ROUTE>-<NNN>
    research/open-problems/     O4-<ROUTE>-<NNN>
    research/algorithms/        ALG4-<ROUTE>-<NNN>
    research/audits/            AUD-V4-<NNN>
    research/features/F4-<ROUTE>-<NNN>-<slug>.md   (one feature = one file)

Route-private working area (notebooks, scripts, artifacts, HANDOFF/REPORT):

    research/agents/R4/<route>/REPORT.md   (created within first 10 tool calls)
    research/agents/R4/<route>/HANDOFF.md  (on handoff)
    tsp/routes/r4_<route>/                 (code; data under data/ which .gitignore
                                            already excludes for tsp/routes/*/data/)

Route codes for Round 4: GE (geometry), PR (probability), DU (duality), RK
(ranking), QV (value prediction), LS (landscape), RE (reverse engineering), SD
(solver design), AT (attribution), EV (evaluation).

## 5. Experimental discipline

1. **Suites are frozen by EV** (`research/solver-discovery/evaluation/`):
   training / dev / val / frozen-test, by instance (never by edge or trace).
   Research agents may tune only on dev; val is used once per candidate for
   confirmation; test is closed until a candidate is frozen. Reference optima
   are for *reporting and offline analysis only*; a solver may never read an
   optimal tour or the optimal value.
2. **Baselines** (EV owns): `vendor/lkh3-official/LKH` built from the recorded
   revision and flags ("repository reference configuration"), a dev-tuned LKH
   config, and GA-EAX where n ≤ 10k. Every reported run names its exact command,
   binary digest, seed set, and budget; `cost_at_budget` (anytime) and final
   verified cost are separate columns; DNF is reported, never dropped.
3. Every tour used in a claim is verified by the independent verifier (permutation
   + recomputed length, TSPLIB distance rules EUC_2D/CEIL_2D/ATT/GEO/EXPLICIT).
4. **Learning cost accounting**: anytime cost must come from timestamped events;
   any feature extraction, model load or inference inside the loop counts
   against the budget. Train cost is reported separately. A model that needs
   numpy in the inner loop must show a distilled/table version of itself.
5. **Controls**: identical-config ablation (mechanism on/off), round-trip and size-
   matched random controls for candidate changes, random ordering control for
   learned ordering, matched-budget control for search control. Every candidate
   solver must be compared against LKH with the *same* parameter budget count.
6. One experiment = one pre-registered prediction (direction, regime, size of
   effect that would matter: **≥ 100 ppm mean gap improvement at equal budget is
   the Round-4 bar for "interesting"; ≥ 500 ppm or a win on the majority of
   instance-budget cells is "promising"**), written before the run. Negative
   outcomes are recorded as FALSIFIED with the mechanism that broke.
7. Timing runs are serial and interleaved (A,B,A,B) on the idle host; record
   load. The host is shared (24 cores, ~1–3 GB free RAM, other agents running):
   wall-clock is noisy, so small effects need paired seeds and CIs; never compare
   numbers measured under different conditions.

## 6. Agent protocol

1. Within the first 10 tool calls: create `REPORT.md` with goal, plan and
   pre-registered experiments; append results as you go (never batch at the end).
2. Re-read this charter's §2 before starting; do not re-run a FALSIFIED line.
3. Make **one** well-understood change per experiment; write the command in the
   report. Persist the smallest complete result before moving on.
4. At ~30 % context, or when the block's question is answered: write `HANDOFF.md`
   (current question, confirmed facts, completed derivations, tried algorithms,
   data paths, falsified conjectures with counterexamples, open difficulties,
   next questions, repro commands, confidence) and stop.
5. Mint IDs only after `ls research/{definitions,lemmas,theorems,counterexamples,empirical-findings,features}`.
   Do not renumber. Retract by status change + `## Correction history`.
6. Graph queries on *instances*, legal tour moves and pure-Python/one-off scripts are free.
   Heavy compute (exact solves at n ≥ 15, LKH/EIG runs > 30 s, matrix χ² over > 600
   trials, ML training) must be submitted to the Lead for scheduling on the compute
   queue (record the request in `REPORT.md` and message the Lead).
7. Cite the repository file and line for any LKH3 claim (e.g.
   `vendor/lkh3-official/SRC/BestKOptMove.c:83`).

## 7. Round-4 success criteria, in order of value

1. A measured, replicated, equal-budget improvement over LKH3 on ≥ 8 cells of the
   val/frozen-test suite, attributable to a mathematical mechanism (not a
   parameter), with the learned form distilled to an explicit formula ≤ 50 ns
   per decision.
2. A theorem or exact counterexample that changes what a correct solver should do
   (e.g. a candidate-generation completeness result, a joint-exchange bound, a
   provable search invariant).
3. A falsification of a previously believed mechanism, with the minimal
   counterexample and the reason it fails — plus a surviving reformulation.
