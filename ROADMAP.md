# ROADMAP — LKH-3 acceleration research

**Goal.** Improve large-scale route-optimisation performance *without*
sacrificing LKH-3's cross-task generality (one solver, TSP/CVRP/VRPTW and
beyond) or its long-run search ability (quality keeps improving under a large
budget). We do not claim to beat LKH-3; Phases 1-2 measure and explain.

**Non-goals for now.** No RL framework, no multi-agent orchestration, no
plugin architecture. Reuse LKH-3 and standard tools first.

---

## Phase 1 — Baseline, instrumentation, diagnosis *(complete)*

| # | Deliverable | Status |
|---|---|---|
| 1.1 | Reference LKH-3 established, version and provenance argued, licence recorded | done — `docs/adr/0001-reference-lkh3-tree.md` |
| 1.2 | Technical survey of LKH-3 internals and prior accelerated work | done — `docs/research/lkh3-internals-and-prior-work.md` |
| 1.3 | 18-instance benchmark across TSP / CVRP / VRPTW with dev/val/test split | done — `experiments/instances.json` |
| 1.4 | Minimal, resumable Python runner: fixed seeds and budgets, full provenance, independent verification | done — `src/lkhbench/runner.py`, 50 tests |
| 1.5 | Performance analysis: where the time actually goes, by module and by task size | done — `data/analysis/profiling.json`, §2 of the report |
| 1.6 | Instrumented build proven not to change search behaviour, overhead measured | done — 13/13 cells bit-identical, overhead +0.1…+22.2%, median +4.7% |
| 1.7 | Default vs tuned parameters vs c4v4 on the tasks c4v4 supports | done — §5 of the report; c4v4 CVRP speedup not reproduced |
| 1.8 | Diagnostic: oracle candidate-edge injection, with random control | done — §3; first protocol retracted (was a no-op), corrected protocol in place |
| 1.9 | Phase 1 report | done — `reports/phase1-report.md` |
| 1.10 | Candidate *size* vs coverage ablation | done — §4 |

**Phase 1 headline.** Candidate coverage is already ~100%, so better candidates
do not buy quality (rejected hypothesis, random-control-verified). TSP time is
79–95% ascent. The Phase 1 claim that CVRP/VRPTW search time is 64–83%
constraint checking was measured at LKH's inferred minimum fleet and is
**provisional** — see `reports/phase2-gate0.md`; it must be re-measured with an
explicit fleet before Phase 2 builds on it.

**Phase 1 corrections found by Phase 2 gate 0** (all applied to the report):
* CVRP "0/3 feasible" was LKH's default fleet inference (K = K_min, 0.06% slack),
  i.e. a tight bin-packing task, not a statement about CVRP.
* The runner did not record the fleet; it now does, for every routing cell.
* `extra_params` was bypassed on one code path, so a pinned fleet could be
  silently ignored — fixed and pinned by a test.

**Known Phase 1 gaps** (carried into Phase 2):
* CVRP/VRPTW profiling covers 3 instances, no XL size.
* Baseline benchmark (18 instances, 3 seeds) is runnable but was not completed
  across every cell within Phase 1's budget; see `data/runs/baseline_*`.
* The injected-oracle arm needs a wider instance set before any conclusion about
  CVRP at scale.

**Exit criteria.** Every reported number reproducible from a run directory;
instrumentation proven behaviour-neutral; at least one hypothesis tested with a
pre-registered control.

---

## Phase 2 — Baseline audit and search-bottleneck mechanisms *(this phase: complete)*

**Goal restated at the start of the phase:** with cross-task generality and
long-run search preserved, find mechanism-level improvements that depend on no
particular training set. No RL or NN training in this phase.

| # | Deliverable | Status |
|---|---|---|
| 2.0 | Gate 0: baseline correctness audit — source provenance, CVRP anomaly root cause, independent-solver cross-check, five-build control matrix, harness fixes | done — `reports/phase2-gate0.md` |
| 2.1 | Fleet rule calibrated on dev instances (5 % capacity slack), recorded per cell | done — `src/lkhbench/problems.py`, `tests/test_phase2_gate0.py` |
| 2.2 | Experiment A: ascent cost — parameter sweep, POPMUSIC, gprof attribution, 1-tree prototype | done — §Q4 of `reports/phase2-report.md` |
| 2.3 | Experiment B: constraint checking — build matrix at equal work, route-scan contract accounting, VRPTW time share | done — §Q3, §Q5 |
| 2.4 | Experiment C: initial tour and fleet at equal work and equal time, fixed-time protocol | done — §Q6 |
| 2.5 | Phase 2 report, raw data, scripts, reproducible commands | done — `reports/phase2-report.md`, `scripts/run_phase2_pipeline.sh` |

**Phase 2 headline.**

* Gate 0's CVRP anomaly was a modelling error — LKH's *minimum* fleet on a
  0.06 %-slack instance. With a 5 %-slack fleet the same instance is feasible in
  3 trials, and PyVRP/HGS finds the published BKS at 27 vehicles.
* c4v4's penalty cache **is** trajectory-preserving but is **1.3-2.4x slower**
  here; its flip build diverges and is a coin toss on quality.
* Preprocessing can be cut **5-7x** with `INITIAL_PERIOD` 30-80 at no measured
  quality loss (5 trials); the ascent is a chain of minimum-1-tree
  computations (`Minimum1TreeCost` ≈ 70 %), not candidate generation.
* Constraint checking is **58 %** (CVRP n=513) to **88 %** (VRPTW n=801) of
  search time, with **~10^5 route scans per accepted improvement** and a
  size-early-exit that **never fires** at `MTSP_MIN_SIZE = 1`.
* Initial tour quality shifts small-budget results by up to 1.5 points and is
  erased by 20 trials; a feasible start alone buys nothing.

**Known Phase 2 gaps** (carried into Phase 3):
* Timing on this host is shared-machine noise: 3 % typical, 20 % observed; the
  fixed-time ladder is 60 s / 300 s, not 10 s / 1800 s.
* VRPTW constraint counters are not instrumented (time share only).
* X-n1001-k43's contract cell needs > 20 min at 1 trial and was not run.
* The frozen test set was used only for final reporting (`RC2_8_1` anytime,
  `X-n1001-k43` stdio probe), never for design.

**Exit criteria met.** Every number reproducible from a run directory;
instrumentation factor measured back to back; negative results kept (§Q3).

---

## Phase 3 — Constraint-checking mechanisms (proposed, pending approval)

The Phase 2 measurements point at three hypotheses, ordered by expected value
(`reports/phase2-report.md` §Q7):

1. **Budget-relative preprocessing policy** — choose the ascent's period from
   instance size and remaining budget (5-7x cheaper preprocessing exists as a
   parameter; the research question is the policy). Test on TSP and routing at
   10/60/300/1800 s.
2. **Per-route feasibility contract with cheap accept-time updates** — walk
   only touched routes, keep trajectory identical, and measure walked units
   (target ≥ 2x fewer) before wall time. c4v4 as the negative control.
3. **VRPTW-first contract accounting** — instrument `Penalty_CVRPTW`, then
   apply (2) to the worst case (75-89 % of search time).

**Candidate-set construction is deprioritised**: coverage is saturated
(Phase 1), a 5-7x cheaper construction already exists as parameters, and an
ideal distance cache buys ≲ 12 % of preprocessing.

---

## Phase 4 — Budget-aware search control

LKH's budget is trials-based with restart-from-incumbent. Candidate: adaptive
kick strength and restart policy driven by stagnation signals. Success =
better anytime curve at large scale, with cross-task generality preserved
(same policy for TSP and VRPTW).

## Phase 5 — Learned or memory-guided candidate ordering *(conditional)*

Only if Phases 2–4 show candidate quality is the binding constraint. Scope:
learn a *candidate reordering*, not a full solver; must remain task-generic
and training-free at deployment if possible.

## Phase 6 — Consolidation and release

Reproduce every Phase 1–5 number end to end; publish patches (research-use
terms only); document when the acceleration does *not* help.
