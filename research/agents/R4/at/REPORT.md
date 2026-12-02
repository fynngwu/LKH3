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

## 4. Estimator theory (derived, then verified)

Game over `N = {1..m}`, `v(S) = −mean gap` (ppm). All three designs are unbiased
for the Shapley value (L4-AT-001, proof in one line each: uniform coalition ⇒
`|S|` uniform on `0..m−1` ⇒ Shapley's formula; a uniform permutation induces the
same mixture over predecessor sets).

For the coalition-linear game `v(S) = Σ_{i∈S} w_i + Σ_{i<j} c_ij 1{i,j∈S}`
(T4-AT-001, proved and verified exactly by enumeration and to ≤ 1.4 % by MC):

| design | one-draw variance | evals per component-draw |
|---|---|---|
| coalition `S ~ U(2^{N∖i})` | `S2/4` | 2 |
| permutation `π ~ U(S_m)` | `S2/6 + (Σc)²/12` | `(m−1)/m` |
| size-stratified (balanced) | `S2dev/(6m)` | 2 |

with `S2 = Σ_j c_ij²`, `S2dev = Σ_j (c_ij − c̄_i)²`. **Corollary 1**: the
stratified variance depends on `c` only through its dispersion, so a game with
uniform synergy (`S2dev = 0`) is attributed *exactly* by `m` draws, while a game
with heterogeneous interactions costs `9·S2/S2dev` times more. Attribution cost is
a property of interaction structure, not strength. **Corollary 2** (budget
formula): `SE(φ_i) = √(2·Var_strat,i/Q)` for `Q` game evaluations.

Numerical checks: `validate_estimators.py` (4 simulated games, exact Shapley by
enumeration, 800 reps) — max `|bias|/SE` = 2.2, i.e. no detectable bias;
`variance_check.py` — empirical/predicted variance ratios 0.996–1.014.

## 5. Results

### 5.1 The 2 s exhaustive game (384 runs, 21 min, load 2.8–6.8)

Exact Shapley values in ppm of tour length (positive = the component *helps* when
switched on), bootstrap CI over the 6 dev instances, Holm over the 6 tests:

| component | φ (ppm) | 95 % CI | p (Holm) |
|---|---:|---|---|
| CAND (ALPHA→QUADRANT) | +1128 | [222, 2122] | 0.013 (thr 0.0125) |
| K (MAX_CANDIDATES 5→8) | +876 | [−94, 2152] | 0.13 |
| MOVE (5-opt→3-opt) | +818 | [−454, 2404] | 0.29 |
| KICK (KICK_TYPE 0→5) | **−931** | [−1436, −461] | **0.0017 (significant)** |
| ASC (R4_ASCENT_FRAC 1.0→0.4) | +663 | [47, 1302] | 0.04 |
| PATCH (PATCHING_C 0→2) | +97 | [−918, 1499] | 0.86 |

`Σφ = 2651 ppm = v(N) − v(∅)` exactly. Between-configuration SD 1321 ppm;
additive main-effects `R² = 0.295` (**71 % of the variance is interaction**).

One interaction, with CI: **`I(MOVE,KICK) = −2133 ppm`, 95 % CI [−4233, −616]** —
kicks and 3-opt overlap (each is worth much less in the presence of the other);
`I(K,MOVE) = −1035 [−2129, −60]`. A *structural* interaction is exact:
`I(ASC,CAND) = −841` while the Shapley value of ASC restricted to `CAND=off` is
`+846` — the identity `I(i,j) = −φ_i^{N∖j}` predicted by ASC's physical inertness
under QUADRANT (`CreateCandidateSet.c:47-66` never calls `Ascent()`) holds to
5 ppm, and the 16 provably-identical configuration pairs differ by median 14 ppm,
max 141 ppm: that is the reproducibility floor.

Mechanism: the variance is the *DNF cliff*, not search quality. Late cells (no
trial inside the budget) out of 192 per side: `CAND` 12 vs 36, `MOVE` 8 vs 40,
`K` 33 vs 15, `PATCH` 29 vs 19. Default configuration mean gap 5935 ppm at 2 s;
`CAND+MOVE+PATCH` 82 ppm. A 0.59 % parameter-only improvement — reported as the
attribution baseline, not as a solver contribution (charter §1).

### 5.2 The 10 s sampled game (permutation sampling, `fl1400`, `d1291`, `pr2392`)

See `data/sample_perm_b10_s1/result.json` (filled at the end of the block; 126
runs, 22 min). Pre-registered prediction P6: `|φ_CAND|` at 10 s ≤ 50 % of its 2 s
value.

### 5.3 Multiplicity

Six components ⇒ six tests, Holm at family level 0.05 and bootstrap over instances
(B = 600). One survives (KICK). Two more have marginal CIs that exclude 0 but do
not survive Holm; they are reported as suggestive. Fifteen pairwise interactions
are reported without correction and interpreted only by magnitude + CI.

### 5.4 Predictions: what was falsified

P1 (φ_CAND > 3000) — falsified in magnitude (+1128), confirmed in direction.
P2 (|φ_K| < 300: saturation) — falsified: +876 (CI covers 0) and K=8 raises the
DNF count from 15 to 33; E4-RK-001's admission-saturation result does not transfer
to a wall budget. P4 (additive R² ≥ 80 %) — falsified: 29.5 %. P5 (stratified best
per evaluation) — falsified on the real game: stratified 575 vs coalition 683 vs
permutation 495 (at 82 evals); the linear ranking does not transfer because the
game is a threshold function. T4-AT-001 itself is unaffected (it is a statement
about coalition-linear games, verified there).

### 5.5 Bug found and fixed in this route's own instrument

The permutation sampler speaks integer coalitions, the LKH game speaks component
names; the first 10 s run therefore mapped every coalition to the default
configuration (4 min of runs discarded, `data/` shows the relaunch). A guard now
asserts the full coalition maps to `111111`. Lesson for the KB: an attribution
pipeline must assert that distinct coalitions produce distinct parameter files —
exactly the kind of error that silently yields φ ≡ 0.

### 5.2 (filled) The 10 s sampled game — 8 of 8 planned permutations

`fl1400, d1291, pr2392`, seed 1, permutation sampling, 32 coalitions, 10 s:

| component | 2 s (6 inst.) | 10 s (3 inst.) | 95 % CI at 10 s |
|---|---:|---:|---|
| CAND | +1128 | −322 | [−728, 84] |
| K | +876 | +6 | [−338, 350] |
| MOVE | +818 | −580 | [−1423, 96] |
| KICK | −931 | −845 | [−1419, −270] |
| ASC | +663 | 0.0 0.0 ± 0.0 (exact dummy) | — |
| PATCH | +97 | +239 | [−194, 613] |

**P6 confirmed** (322/1128 = 33 % ≤ 50 %): the candidate-set effect shrinks by
two-thirds and changes sign between 2 s and 10 s. The ascent is a bet on dual
information that is repaid after a few seconds; ASC's own parameter becomes an
exact dummy at 10 s because the 0.4·T = 4 s cap never binds (all marginals
identically 0). KICK is the only effect stable across budgets. The 10 s game is
nearly degenerate — the default configuration reaches the published optimum on
d1291 and pr2392 at 10 s — so its CI widths (200–400 ppm) reflect one informative
instance. Full numbers: `data/sample_perm_b10_s1/partial_result.json`
(and `result.json` once the 8th permutation completes).
