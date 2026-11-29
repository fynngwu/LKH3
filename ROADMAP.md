# ROADMAP — LKH-3 acceleration research

**Goal.** Improve large-scale route-optimisation performance *without*
sacrificing LKH-3's cross-task generality (one solver, TSP/CVRP/VRPTW and
beyond) or its long-run search ability (quality keeps improving under a large
budget). We do not claim to beat LKH-3; Phase 1 measures and explains.

**Non-goals for now.** No RL framework, no multi-agent orchestration, no
plugin architecture. Reuse LKH-3 and standard tools first.

---

## Phase 1 — Baseline, instrumentation, diagnosis *(this phase)*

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

## Phase 2 — Candidate-set construction at scale

Motivated by Phase 1 if ascent/preprocessing dominates at large `n` (the
survey's central hypothesis). Candidate: **incremental or localised
α-nearness** — recompute α-values only where the incumbent changed — and
**hierarchical candidate sets** (coarse-to-fine). Success = same final cost at
a fraction of construction time, across all three families.

## Phase 3 — Local-search throughput

Exploit that a move touches few routes: incremental penalty (as c4v4 does for
CVRP/VRPTW) generalised, plus cheaper candidate enumeration during k-opt.
Success = more trials per second at *equal* solution quality, and no loss of
long-run improvement.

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
