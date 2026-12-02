# Route AT — HANDOFF (Round 4)

Written 2026-12-02 18:52, block still running (the 10 s pass was queued after this
file was started; the numbers of §3 are filled in the same session — see
`REPORT.md` §5 for the final tables).

## 1. Question

Attribute solver performance to components cheaply and honestly; turn the
attribution into an objective for automatic algorithm search.

## 2. Confirmed facts (this session)

1. **Component space, verified at file:line** (`tsp/routes/r4_at/components.py`,
   `REPORT.md` §2). Six live components used in the game: CAND (ALPHA vs
   QUADRANT), K (MAX_CANDIDATES 5 vs 8), MOVE (5 vs 3), KICK (KICK_TYPE 0 vs 5),
   ASC (R4_ASCENT_FRAC 1.0 vs 0.4), PATCH (PATCHING_C 0 vs 2). Two more live but
   excluded from the game: INIT (WALK vs GREEDY), TRIALS.
2. **Three components are inert in the default configuration** and must not be
   attributed an effect: PATCHING_A/PATCHING_C while PATCHING_C = 0 (the whole
   `PatchCycles` machinery is unreachable, `ReadProblem.c:746-759`),
   NONSEQUENTIAL_MOVE_TYPE (derived, `ReadProblem.c:752-754`), SUBSEQUENT_MOVE_TYPE
   when 0 (`ReadProblem.c:742-744`).
3. **Protocol trap.** `MAX_TRIALS` defaults to `Dimension` (`ReadProblem.c:504-505`)
   and `TIME_LIMIT` is measured from program start (`LKHmain.c:20`). At 2 s on
   n≈1000 a default run therefore *exits before the budget* (pr1002: 1002 trials
   in 0.24 s). Every AT cell uses `MAX_TRIALS = 10^7` so that the wall budget is
   the operative budget. Consequence for other routes: a short-budget LKH run is
   not automatically time-bound, and the trial count is either 0, the full
   `Dimension`, or time-capped depending on the instance.
   This also contradicts the *mechanism* cited by E4-LS-004 (a deadline that
   extends T beyond preprocessing at `ReadProblem.c:755`); in the vendored tree
   line 755 is the patching clamp and there is no `TimeLimit` code in that file.
   Flagged to the Lead, not propagated (charter: an integrity alarm needs a
   second party).
4. **Estimator theory** (D4-AT-001, L4-AT-001, T4-AT-001): all three designs are
   unbiased for Shapley; for a coalition-linear game
   `Var_coal = S2/4`, `Var_perm = S2/6 + (Σc)²/12`, `Var_strat = S2dev/(6m)`,
   verified exactly by enumeration and to ≤ 1.4 % by Monte Carlo. Consequence:
   attribution cost is set by interaction *heterogeneity* `S2dev`, not by
   interaction strength; a uniform-synergy game is attributed exactly by m draws.
5. **Budget overruns are component-dependent**: a few configurations run 4× past
   the nominal 2 s budget (`wall 8.3 s`) because the time check happens only
   between trials (`FindTour.c:52-55`) and one trial becomes expensive. Any
   equal-budget table must report the overshoot distribution, not just the mean.

## 3. Data

- `tsp/routes/r4_at/data/exhaustive_b2_s1/` — 2 s, 2^6 = 64 coalitions × 6 dev
  instances (seed 1), per-cell `run.par`, `trials.csv`, `tour.tsp`, `meta.json`.
- `tsp/routes/r4_at/data/attribution_b2_s1.json` — Shapley, interactions, Holm,
  variance decomposition, estimator replay, predicted SE.
- `tsp/routes/r4_at/data/estimator_validation.json`, `variance_formulas.json` —
  the simulated-game checks of the estimator.
- `tsp/routes/r4_at/data/exhaustive_b2_s1__maxTrials_eq_n_SUPERSEDED/` — the run
  with the default `MAX_TRIALS = n`; kept as evidence for fact 3.
- 10 s pass: `tsp/routes/r4_at/data/sample_<design>_b10_s1/`.

## 4. Repro

```bash
.venv/bin/python tsp/routes/r4_at/validate_estimators.py   # bias of the estimators
.venv/bin/python tsp/routes/r4_at/variance_check.py        # variance formulas
.venv/bin/python tsp/routes/r4_at/run_exhaustive.py 2 1    # 384 runs, ~22 min
.venv/bin/python tsp/routes/r4_at/analyze.py 2 1           # attribution tables
.venv/bin/python tsp/routes/r4_at/run_sample.py 10 fl1400,d1291,pr2392 perm 8 1
```

## 5. Open

- 10 s attribution (P6: does |φ_CAND| shrink by half?) — running.
- Seed stability: only seed 1 per instance in the 2 s game (budget cap); the
  bootstrap CI over 6 instances is the honest error bar, not a seed CI.
- One generation of the evolutionary search on the attribution-weighted objective
  was defined (ALG4-AT-001) but not run: the 60 min benchmark cap was exhausted by
  the two attribution passes.

## 6. Results (filled 19:18)

KB records minted: **D4-AT-001** (attribution game), **L4-AT-001** (coalition and
permutation sampling are unbiased — with the `p ≠ 1/2` trap), **T4-AT-001**
(variance of the three estimators on coalition-linear games + "attribution cost =
interaction heterogeneity"), **E4-AT-001** (2 s game: 71 % interaction variance,
DNF-cliff mechanism, noise floor), **E4-AT-002** (protocol facts + measured cost of
an honest attribution), **E4-AT-003** (budget dependence / sign flip),
**ALG4-AT-001** (Shapley-guided coalition evolution, defined, **not run**).

2 s, exhaustive 2^6, 6 dev instances, 384 runs: φ (ppm, + = helps) CAND +1128
[222, 2122]; K +876 [−94, 2152]; MOVE +818 [−454, 2404]; KICK −931 [−1436, −461]
(only Holm-significant); ASC +663 [47, 1302]; PATCH +97 [−918, 1499]. Σφ = 2651 =
v(N) − v(∅). Additive R² = 0.295. I(MOVE,KICK) = −2133 [−4233, −616].
Structural identity verified: I(ASC,CAND) = −841 vs φ_ASC(CAND=off) = +846
(5 ppm), 16 provably-identical pairs differ by median 14, max 141 ppm.

10 s, permutation sampling, 3 instances, 8/8 perms: CAND −322 [−728, 84],
KICK −845 [−1419, −270], MOVE −580, K +6, PATCH +209, ASC exactly 0 (dummy).

Estimator cost at 2 s (measured replay): stratified 24 draws/component = 288 game
evals = 58 min on 6 instances → ±232 ppm; permutation 16 perms (82 evals) → ±495;
coalition 24 → ±523. At 10 s the same thing costs 3× less per eval set.

## 7. Confidence

High: the component map, the estimator algebra, the protocol facts, the 2 s
Shapley magnitudes (exhaustive, so no sampling error; CIs cover instance
heterogeneity only), the interaction sign.
Medium: the 2 s attribution under a different DNF convention (see "worst" mode in
`data/attribution_b2_s1.json`: MOVE becomes the largest positive, PATCH negative).
Low: anything about 10 s beyond "CAND shrinks, KICK stays negative" — the 10 s
game is nearly degenerate on this instance set.
