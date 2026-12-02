# ROOT_HANDOFF — autonomous TSP research

> **Current entry point: Round 4 (solver discovery).** Read
> [RESEARCH_STATE_ROUND4](research/RESEARCH_STATE_ROUND4.md), the
> [Round-4 charter](research/RESEARCH_PROMPT_ROUND4.md), the
> [method registry](research/METHOD_REGISTRY_ROUND4.md) and
> [block-1 report](research/solver-discovery/reports/round4-block1.md).
> For Round 3 mathematics, use the [closed-round index](research/INDEX-ROUND3.md)
> and its scoped independent verdicts. Do not treat individual historical
> proofs or experiments below as current evidence.

## Round 4 — state at 2026-12-02 18:45

**Dispatched:** 10 routes (GE, PR, DU, RK, QV, LS, RE, SD, AT, EV), 8 concurrent
(host cap). GE and RK finished block 1 and wrote HANDOFF.md; EV, DU, PR, QV, LS,
RE, SD, AT were live at close.

**Established (EMPIRICAL, dev, pre-EV-interleaving):**
1. LKH's α-candidate pipeline costs 1.3 s at n≈1.3–2.4k and ~24 s at n=5000
   (Held–Karp ascent). Below preprocessing + one orbit, LKH writes **no tour**.
2. `CANDIDATE_SET_TYPE=QUADRANT` skips the ascent (prep 0.01–0.06 s): fl1400 @2 s
   14 731 → 50 ppm; u5k @15 s DNF → 5 079 884. At n=2392 α wins above ≈7–8 s
   because it halves per-trial cost (8–13 vs 14–23 ms) — break-even model in
   `research/notes/lead-round4-candidates.md`.
3. Candidate *admission* is saturated at k ≥ 5 (E4-AUX-001 verifying E4-RK-001);
   candidate *ordering* is at seed-noise level. MF-01 as framed is closed.
4. **PROVEN:** no β∈[1,2] single-edge lune filter is sound (X4-GE-001).
   **EMPIRICAL:** RNG-lune-empty adds +0.258 conditional tour-rate over 9/9 dev
   instances but costs ~10² ns/edge — not deployable.
5. Learning-loop mechanics that matter: within-instance rank normalisation is
   mandatory; `rank:ndcg` degenerates on all-positive groups; EXPLICIT instances
   (pa561, si535, si1032, si175) have no usable coordinates.

**Next bets, in order (none started):**
- *Perturbation-local repair with persistent don't-look bits* — at n≈2.4k each
  trial is a full re-descent at 8–13 ms even though a double-bridge kick changes
  4 edges; `LinKernighan.c:60-70` reactivates **all** nodes every trial. A 5×
  cheaper trial multiplies the effective budget. Highest-value untested lever.
- Compressed candidate sets (k = 1–2) with a learned/derived score — the only
  regime where a score can still beat distance ranking (ceiling 0.715 at k=2 on
  pr1002).
- Recombination under an admissible bound (SD, running).

**Instruments:** `vendor/builds/r4-src/LKH` = reference + patch 0001 (per-trial
CSV `R4_TRIAL_FILE`) + patch 0002 (`R4_ASCENT_FRAC`, `R4_CAND_ORDER`),
identity-verified; diffs in `research/solver-discovery/experiments/patches/`;
driver `research/solver-discovery/experiments/run_trials.py`.

**Provenance note:** commit `0ca96e3` adopts uncommitted working-tree changes
from the Round-3 session as found; they were not re-verified in Round 4.

---

> **Mathematics entry point:** the [Round 3 index](research/INDEX-ROUND3.md),
> [registry](research/registry.md), and the latest dated section in each route's
> HANDOFF. [AUD-V instructions](research/audits/README.md) govern promotions;
> individual Round 1/2 status claims below are historical, not current evidence.

## Round 3 continuation

- Continue with a guarded exact joint-exchange experiment, not a wider
  parameter sweep. Instantiate the conditions in the Round 3 fusion record and
  [evaluation gates](research/notes/lead-round3-evaluation-gates.md). Run a
  structural correctness oracle first, then freeze a solver-only input path.
- Author data and independent V data have separate paths. A `PASS` on a
  corrected lemma is not retroactive validation of the original proof or its
  old empirical table. Read the dated correction histories before reusing scripts.
- The active-agent cap is 8. Rotate the ten routes, keep one live writer per
  route (especially V and the shared toolkit), and persist the smallest
  complete result before moving to another research question. Start new
  contexts from these files rather than bulk-loading historical notebook logs.
- Preserve the historical experiments, but do not regenerate the old multi-minute
  sweep as a default. New experiments should name the instance, exact move/graph
  convention, whether they are exhaustive or sampled, seed and resource budget.

## Round 1 historical handoff

**Session:** 2026-12-01 16:42 → 17:30 (Asia/Shanghai). Closed at user request.
**Repo:** /home/wufy/projects/LKH3  ·  **Next action:** a fresh Root Agent session
(or the user) resumes from this file, then `research/registry.md` and
`research/routes/*/HANDOFF.md`.

## 1. Global research goal

Mathematics-driven discovery for the TSP: build a persistent knowledge base about
optimal/near-optimal tour structure, solution-space laws and search dynamics;
prove lemmas/theorems, test falsifiable conjectures with exact small-n
enumeration, hunt counterexamples, and derive original algorithms whose value is
checked fairly against LKH-3.0.6 and GA-EAX. Performance is one criterion, not the
only one. Charter: `research/MATHEMATICS_PROGRAM.md`. Protocol/eval rules:
`research/algorithm_eval_protocol.md`. LKH/EAX/TSPLIB are instruments.

## 2. Budget / environment

* No explicit token/time budget was set by the user; session closed voluntarily
  before the natural end. Next session should set an explicit budget up front.
* Host: 24 cores, ~15 GB RAM of which ~1-3 GB free (a Windows VM holds ~8 GB);
  ~8-12 concurrent agent processes are viable but timing measurements are
  load-sensitive. Timing-sensitive runs: one process, pinned core, idle host.
* Agent-session limit observed: 8 concurrent children. Research routes must be
  rotated (see §6); inactive agents can be resumed with `send_message`.

## 3. State of the repository (what exists and is trustworthy)

| area | state | where |
|---|---|---|
| TSP harness | `tsp/harness.py`: TSPLIB parse (EUC_2D/CEIL_2D/ATT/GEO/EXPLICIT), independent tour verification, benchmark suite dev/val/test, fresh-process runners (LKH/EAX/ours), **timestamped streaming anytime logs**, rglob result loading, paired bootstrap+sign-test `compare`, `audit` with coverage counts. Verified vs LKH on 10 TSPLIB optima. | `tsp/harness.py` |
| benchmark suite | TSPLIB 10 instances + generated uniform/clustered/grid/mixed 1k–50k, dev/val/test splits, budget ladders | `tsp/harness.py`, `tsp/instances/generated/` |
| TSPLIB case library | **111 instances** (78 EUC_2D, 17 EXPLICIT, 10 GEO, 4 CEIL_2D, 2 ATT) all parse; `published_optima.json` from a Wayback snapshot of Reinelt's STSP table; reference tours partially populated (~12 at close; lab was checkpointing) | `data/raw/tsplib/` |
| LKH-3.0.6 | reference build + calibration facts | `vendor/lkh3-official/LKH`, `research/notes/lead-log.md` |
| GA-EAX | vendored (Apache-2.0, upstream commit 1e4b2c5), reproducible build, independently validated (eil101 629, pr1002 259045, pr2392 378032); baseline grid done; **O(n²) memory, n≤~10k practical, CPU-clock cutoff** | `tsp/baselines/eax/` |
| knowledge base | directories + record template + ID convention `<TYPE>-<ROUTE>-<NNN>`; only a few records at close (labs were mid-first-block) | `research/{definitions,conjectures,...}/` |
| route report/handoff files | `research/routes/<route>/REPORT.md` + `HANDOFF.md` (file-first protocol) | `research/routes/` |
| verifier audit | protocol bugs found + fixed; R6 §1.4 FAIL; Delaunay counterexample PASS | `research/audits/`, `research/routes/V/` |

## 4. Important results so far (verified or well-measured)

**Auxiliary measurements (performance context, not math results):**
* LKH-3 preprocessing (paid before any trial) ≈ 2.4e-7·n^2.16 for n=1k–5k
  (0.65 s @1k → 24.6 s @5k); n=20k did not finish preprocessing in 562 s CPU on
  the loaded host. `TIME_LIMIT` **includes** preprocessing but is only checked
  between trials, so if B < preprocessing time a default LKH run writes no tour.
* Alpha-candidate generation has an O(n²) floor (~4.1 s @n=5k) that
  `CANDIDATE_SET_TYPE=DELAUNAY` removes (0.10 s) while the dual bound matches
  ALPHA to ≤0.001% on four instances.
* NEGATIVE: at u5k B=60 s, ten configs spanning preprocessing 0.03–32.9 s all give
  5,077,322–5,084,851 (0.15% spread) → "cut preprocessing to win anytime quality"
  is refuted except at the DNF boundary. This is a kept negative result.
* EAX: cannot beat LKH at equal *quality* on the cells measured; its wall budget
  is not comparable without grace; n≥~13k infeasible (memory). Honest scope limit
  for the final performance section.

**Mathematical results (first block, partial):**
* **X-MC (verified by independent reviewer):** explicit 8-point Euclidean
  instance whose *unique* optimal tour (cost 2448) contains an edge that is in
  none of weak Delaunay, Gabriel, RNG, β=1.5 (coordinates in
  `research/notes/mc-prob.md` / audit). Existence is classical provenance; the
  empirical non-Delaunay rate by n is the original part (being consolidated).
* **E-MC (draft):** edge nearest-neighbour-rank statistics of near-optimal tours
  on 10 dev instances (minrank≤2 covers 91–100%, maxrank≤10 covers 95.6–100%;
  grid instances are extreme) — to be consolidated into a records file.
* **R4 auxiliary observation (1 instance):** boundary-repair excess hypothesis
  rejected as stated: cross-cell cost share *rises* 12.9%→24.5% while total cost
  falls 12.7% — construction excess is intra-cell, not boundary.
* **R6 auxiliary:** candidate-file injection semantics verified (round-trip
  control), α/Pi dumps produced; its §1.4 budget claim was **refuted** by the
  verifier and must stay corrected.

## 5. Principal obstacles / blocked points

1. **Toolkit was never built** (`tsp/mathtools/` empty; agent limit rotated
   before TOOL started). All labs wrote ad-hoc code; exact ground truth is
   duplicated across `/tmp` and is not yet reusable. THIS IS THE FIRST THING THE
   NEXT SESSION SHOULD FIX (one agent, ~60 min) — it is a bottleneck for every
   math route.
2. **KB records are mostly unpublished** — labs kept results in notebooks and
   were mid-publishing when the session closed. The Handoff files carry the
   formal claims; a successor must transcribe/verify them into `research/` records.
3. **M-B and M-G routes never started** (agent-slot rotation). Both have handoff
   skeletons; launch them next.
4. **Context-usage monitoring**: DSH internally tracks session usage (session
   controller / client modules) but **no agent-facing tool exposes my own context
   percentage**; subagents can be spawned/continued/left inactive, and a session
   ends when its turn ends. There is **no native automatic 30%-handoff relay** —
   it required external orchestration. This session approximated it with
   file-first HANDOFF.md + session restart by the user. Next session should either
   (a) have the user/orchestrator restart at checkpoints, or (b) implement a small
   external wrapper around `dsh` that monitors session usage and relaunches.
5. Fair performance comparison protocol is fixed in code but EAX/LKH asymmetry
   and load-sensitivity remain; final performance numbers must be re-measured
   serially interleaved, and no old table should be quoted.

## 6. Agent roster at close (all told to write HANDOFF and end)

| route | lab | final state |
|---|---|---|
| M-A graph/combinatorics | math-graph | first block running at close; handoff required |
| M-B computational geometry | — | not started (handoff skeleton) |
| M-C probability/statistics | struct-stats | results drafted; publishing + handoff |
| M-D dynamics/topology | large-n | definitions stage; handoff |
| M-E math programming/duality | dual-lab | §1.4 fix + publishing + handoff |
| M-F information/statistical physics | sched-lab | first block running; handoff |
| M-G open mathematics | — | not started (handoff skeleton) |
| TOOL toolkit | block-lns | tool spec + DP tool preserved; toolkit not built |
| V review | verifier | FAIL/PASS reviews done; handoff |
| DATA | tsplib-cases | 111 instances; tours partial; checkpoint + handoff |
| AUX | eax-baseline, sched-lab(R1), large-n(R4), dual-lab(R6), block-lns(R2) | demoted/closed; notes + aux findings preserved in `research/notes/` |

## 7. Next-session plan (recommended order)

1. **Read**: this file → `research/registry.md` → `research/routes/*/HANDOFF.md`
   (do NOT bulk-read notebooks/logs).
2. **Consolidate KB** (one agent): transcribe the handoffs' formal claims into
   `research/{definitions,conjectures,empirical-findings,counterexamples,...}`
   records with IDs, template sections, status and provenance; verifier reviews.
3. **Build `tsp/mathtools/`** (one agent, the TOOL handoff has a 4-step plan):
   exact Held-Karp (+all optimal tours), local search/enumeration, geometry,
   statistics, basin tools; cross-check against the independent verifier toolkit.
4. **Launch M-B and M-G** (two fresh agents, handoff skeletons exist); resume
   M-A/M-C/M-D/M-E/M-F successors from their HANDOFF files. Keep ≤8 concurrent;
   rotate rather than over-subscribe.
5. **Cross-route fusion** per `research/derivations/DR-FUSION-000-plan.md`
   (F1 certified edge filter, F2 membership score, F3 landscape control, F4
   invariant recombination, F5 embeddings) once ≥2 routes have blocked-in records.
6. **Only then** derive `ALG-*` records and run the frozen, serial, interleaved
   evaluation (`research/algorithm_eval_protocol.md`), including honest EAX scope.
7. Set an explicit global budget and a checkpoint cadence; write ROOT_HANDOFF.md
   at every checkpoint, not only at the end.
