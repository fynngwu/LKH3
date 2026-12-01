# HANDOFF — M-E route (mathematical programming & duality for TSP)

- **Route:** M-E. **Owner:** dual-lab (next session: new M-E lab).
- **Date:** 2026-12-01. **Status:** active, first block published; experiments
  reproducible, no running jobs left by this session (except optional probes;
  check `ps`/`job_list`).
- **Read first:** `research/MATHEMATICS_PROGRAM.md`,
  `research/templates/KNOWLEDGE_RECORD.md`, `research/routes/ME/REPORT.md`,
  `research/notes/me-dual.md`, then KB records D-ME-001, L-ME-001, T-ME-001,
  T-ME-002, X-ME-001, E-ME-001. Legacy instrument: `research/notes/r6-dual-candidates.md`.
- **Write scope:** `tsp/routes/r6_dual/**`, `tsp/runs/r6dual/**`,
  `research/notes/me-*`, `research/routes/ME/**`, KB files tagged ME.
- **Budget/cores:** `taskset -c 14`; <=2 processes; `.venv/bin/python`
  (numpy 2.5.5, scipy 1.18.1, networkx 3.7 available).

## Current math problem

Certified edge exclusion for symmetric TSP from dual/relaxation information:
under what conditions can edge e be *proved* absent from every optimal tour,
given (i) a valid upper bound UB (any tour) and (ii) a dual object (1-tree π,
α-nearness, MST forcing gain, later 2-matching/subtour LP dual)? We have the
sound criterion: `LB_e(π) > UB ⇒ e ∉ T*` for the v-rooted Held–Karp 1-tree
(T-ME-001) and the O(1) forcing-gain formula (T-ME-002), plus the exact
interpretation of LKH's α as MST forcing sensitivity (L-ME-001).

## Established (see records for complete proofs)

- D-ME-001 definitions; L-ME-001 MST forcing sensitivity = α (proved);
  T-ME-001 certified exclusion theorem (proved); T-ME-002 forced-1-tree
  sensitivity formula (proved); X-ME-001 naive criteria fail (decisive
  counterexamples); E-ME-001 small-n exclusion power / AUC ranking.
- Instrument facts: LKH TIME_LIMIT includes preprocessing (correction in
  `r6-dual-candidates.md` §1.4 — the earlier `TIME_LIMIT=B−preproc` rule is
  INVALID); LKH's `Minimum1TreeCost` numerically equals `max_v` classic
  v-rooted min 1-tree in tested cases (unproved).

## Unproven / conjectures (next session's attack)

1. **Forced-dual strengthening**: `max_π L_{v,e}(π)` (per-edge forced 1-tree
   dual) is strictly greater than L_{v,e}(π*) for a global π* on a positive
   fraction of edges, and increases certified exclusions by ≥X at fixed UB−LB.
   No conjecture record yet — needs a record C-ME-001 + numerics.
2. The `max_v` identity for LKH's 1-tree: exact characterization + proof
   (currently numerically supported on 4 cases only).
3. α vs 1-tree forcing gain: α is the MST forces; the 1-tree forcing gain uses
   MST(V\{v}); relationship open (X-ME-001c has numerical evidence of
   non-domination).

## Main mathematical obstacle

The 1-tree relaxation's forcing sensitivity is a *tree* sensitivity (MST
exchange); a gap `UB − LB` does not transfer to edge exclusions unless the
forced *dual* is re-optimized per edge, because the forcing gain is computed
against a π optimized without the forced edge. Also the HK dual is only
"tight" (LB=OPT) on many small instances but has 0.5–2% gap at n≥1000, where
plain forcing excludes very few edges. The decisive question is whether a
*per-edge* dual (or the subtour LP dual, which dominates HK) yields enough
exclusion at realistic gaps to prune search.

## Next concrete questions (smallest decisive experiment first)

1. Compute forced dual per edge: subgradient ascent on `max_π L_{v,e}(π)` for
   all edges of one n=12 instance; measure `Δ*_e − Δ_e(π*)`, count new
   exclusions; compare to LP `min c·x s.t. x_e=1` reduced-cost exclusion.
2. Subtour-LP (degree constraints + subtour cuts) with scipy linprog + networkx
   min-cut separation for n≤80; compare exclusions vs 1-tree at equal UB;
   check HK-bound = subtour-LP-value relation numerically (dominance).
3. Realistic-gap study: TSPLIB eil51/berlin52/eil101 exact optima (published;
   tours: run LKH to published optimum, verify length) + our ascent LB; count
   certified exclusions vs gap; identify regime where exclusions are nonempty.

## Must-read / must-reuse

- `tsp/routes/r6_dual/common.py` — LKH runner, candidate/π file I/O, LKH-exact
  α via `mst_path_max_alpha`, kNN/quadrant sets; `control_roundtrip.py` (proved
  bit-identical injection control); `me_dual.py` (rooted 1-tree, MST, Held–Karp
  DP, random instances); `me_experiments.py` (exclusion/AUC harness).
- LKH source of truth for α: `vendor/lkh3-official/SRC/GenerateCandidates.c`,
  `Ascent.c`, `Minimum1TreeCost.c`, `CreateCandidateSet.c`, `GetTime.c`,
  `LKHmain.c`.
- Instance/data: `data/raw/tsplib/instances/` (+ `published_optima.json`);
  `data/raw/tsplib/tours/` empty at handoff; `tsp/mathtools/` may exist by now
  (toolsmith) — check before rewriting exact DP.
- Complements: M-A (combinatorial exclusion), M-B (geometric necessary
  conditions) — fusion candidate: 1-tree/α exclusion × geometric filters.

## Running experiments / resume

None left intentionally running. To reproduce first block:
```
taskset -c 14 .venv/bin/python tsp/routes/r6_dual/me_experiments.py   # ~2 min
```
Then inspect `tsp/runs/r6dual/me/small_random.json`; the analysis snippets are
in `research/notes/me-dual.md`. Note: `exp_budget.py` was corrected (equal-CPU
mode removed after verifier FAIL) — do not resurrect the old rule.
