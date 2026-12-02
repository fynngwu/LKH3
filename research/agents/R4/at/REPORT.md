# Route AT — Algorithm-component attribution and evolution (Round 4)

Opened: 2026-12-02 18:18 Asia/Shanghai. Agent: `at` (route R4-AT).
Working dir `/home/wufy/projects/LKH3`. Code: `tsp/routes/r4_at/`. Artifacts: `tsp/routes/r4_at/data/`.
Instrumented build: `vendor/builds/r4-src/LKH` (sha256 in every `design.json`).

## 0. Question

Attribute solver performance to components cheaply and honestly, so that research
effort goes where the variance is — and turn the attribution into an objective for
automatic algorithm search.

## 1. Plan (pre-registered before the main run; written 18:44 while the 2 s
factorial was still executing — the pre-registration is *not* blind to the
Lead's earlier probe, see §3)

1. **Component space**, verified line-by-line against `vendor/builds/r4-src/SRC`
   (§2). Only components whose toggle changes an executed code path are admitted;
   a component that is unreachable in the default configuration is recorded as
   inert instead of given a fake effect.
2. **Estimator.** (a) random-coalition ablation, (b) permutation sampling,
   (c) size-stratified coalition sampling, with closed-form bias/variance for the
   coalition-linear (pairwise) game, verified by Monte Carlo on simulated games
   *and* replayed on the measured game. (§4)
3. **Game.** v(S) = −(mean relative gap in ppm over the dev cells), components on
   = variant configuration. Budgets 2 s (exhaustive 2^6 = 64 coalitions on 6 dev
   instances ⇒ exact Shapley, exact interactions) and 10 s (sampling design, since
   64 evaluations would cost ~64 × 4 × 10 s = 43 min on its own).
4. **Report** main effects with bootstrap CIs over instances, Holm correction over
   the 6 components, one non-additive interaction, the variance decomposition, and
   the measured cost of each design. (§5)
5. **Evolution** only if the benchmark budget allows (§7).

### Pre-registered predictions (2 s game, 6 dev instances, seed 1)

| # | prediction | falsified if |
|---|---|---|
| P1 | φ_CAND > +3000 ppm: switching ALPHA→QUADRANT (no ascent) is the single largest component effect at 2 s | \|φ_CAND\| < 1000 ppm or sign negative |
| P2 | \|φ_K\| < 300 ppm: MAX_CANDIDATES 5→8 is saturated (replicates E4-RK-001) | \|φ_K\| ≥ 1000 ppm |
| P3 | I(ASC,CAND) is the largest pairwise interaction and its 95 % CI excludes 0; I(PATCH,MOVE) is second | another pair is larger, or the CI covers 0 |
| P4 | the additive main-effects model explains ≥ 80 % of between-configuration variance | < 60 % |
| P5 | at equal game-evaluation cost, RMSE(stratified 24) < RMSE(coalition 24) < RMSE(permutation 8) | ordering violated |
| P6 | at 10 s, \|φ_CAND\| is ≤ 50 % of its 2 s value (the ascent is repaid at longer budgets) | \|φ_CAND\| at 10 s > 75 % of the 2 s value |

Round-4 bar for "interesting": ≥ 100 ppm mean gap improvement at equal budget;
this route's *primary* quantity is the attribution itself, so effects are reported
in ppm with CIs and graded EMPIRICAL, not "interesting/not".

## 2. Component space (verified against this build)

| comp | off (default) | on | takes effect at | live? |
|---|---|---|---|---|
| CAND | ALPHA | `CANDIDATE_SET_TYPE=QUADRANT` | `CreateCandidateSet.c:47-66` skips `Ascent()`; `:78-80` is the ALPHA branch | yes |
| K | `MAX_CANDIDATES=5` | `=8` | `CreateCandidateSet.c:146-149`, `GenerateCandidates.c:55-58,113,142` | yes |
| MOVE | `MOVE_TYPE=5` | `=3` | `ReadProblem.c:766-769` (`BestMove = BestOptMove[MoveType]`), `BestKOptMove.c:35` | yes |
| KICK | `KICK_TYPE=0` (no kick) | `KICK_TYPE=5` | `ChooseInitialTour.c:38-42`, `LinKernighan.c:84,122` | yes |
| ASC | `R4_ASCENT_FRAC=1.0` | `=0.4` | `Ascent.c:95-96` (patch 0002) | yes |
| PATCH | `PATCHING_C=0` | `=2` | `ReadProblem.c:746-759` (PatchingC>0 selects `BestKOptMove`), `PatchCycles.c:48`, `BestKOptMove.c:139-144` | yes |
| INIT | `INITIAL_TOUR_ALGORITHM=WALK` | `GREEDY` | `ChooseInitialTour.c:44-60` | yes (trial 1 only) |
| TRIALS | `MAX_TRIALS=-1` ⇒ `=Dimension` (`ReadProblem.c:504-505`) | `=40` | `FindTour.c:43,51,52-55` | yes |

**Inert in the default configuration (do not attribute an effect to them):**
`PATCHING_A/PATCHING_C` while `PATCHING_C=0` (the whole `PatchCycles` machinery is
unreachable), `NONSEQUENTIAL_MOVE_TYPE` (derived at `ReadProblem.c:752-754`, not
independently settable for TSP), `SUBSEQUENT_MOVE_TYPE` when 0
(`ReadProblem.c:742-744`).

Protocol fact found while setting up (matters for *every* short-budget comparison
in the programme): `MAX_TRIALS` defaults to `Dimension`, so at 2 s on n≈1000 LKH
**exits before the time limit** (pr1002: 1002 trials in 0.24 s at
`CAND=QUADRANT`). All AT cells therefore run with `MAX_TRIALS=10^7` so that the
wall budget is the operative budget in every cell; the default (`=n`) is kept in
`data/exhaustive_b2_s1__maxTrials_eq_n_SUPERSEDED/` for the record.

## 3. Status log

(append-only; newest last)

- 18:18 session start; charter, MF-09, INSTRUMENTS §6/§7, lead candidate notebook read.
- 18:22 estimator validation on simulated games (`validate_estimators.py`):
  all three designs unbiased (bias/SE ≤ 2.2 over 800 MC reps).
- 18:27 variance formulas corrected and verified to ≤ 1.4 % (`variance_check.py`):
  `Var_coal = S2/4`, `Var_perm = S2/6 + (Σc)²/12`, `Var_strat = S2dev/(6m)`.
- 18:34 first 2 s factorial launched with default `MAX_TRIALS`; stopped after one
  instance (pr1002 exited before the budget, see §2) and relaunched with
  `MAX_TRIALS=10^7`.
