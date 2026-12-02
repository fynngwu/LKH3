# E4-AT-002 — Protocol facts that decide short-budget attributions: MAX_TRIALS = n, budget overruns, and the cost of an honest estimator

- **Type:** Empirical Finding (instrument / measurement)
- **Route:** AT
- **Owner:** at
- **Date:** 2026-12-02
- **Status:** numerically supported (source + 384-cell factorial + estimator replays)
- **Strength:** source line + measurement
- **Provenance:** [ORIGINAL] found while setting up the AT game; relevant to every route
- **Review:** unreviewed
- **Dependencies:** E4-AT-001, T4-AT-001, INSTRUMENTS §6

## 1. `MAX_TRIALS` defaults to `Dimension`, so a short run is *not* time-bound

`ReadParameters.c:518` sets `MaxTrials = -1`; `ReadProblem.c:504-505` replaces it
with `Dimension`. `TIME_LIMIT` is measured from program start (`LKHmain.c:20`),
and the loop breaks before a trial when the budget is spent (`FindTour.c:51-55`).

Consequence measured at `TIME_LIMIT = 2`: with default parameters on pr1002
(n=1002), LKH executes **1002 trials in 0.24 s and exits at 0.24 s** — 8× inside
the budget. With `MAX_CANDIDATES = 5` and a slower branch it runs 2.01 s and is
time-capped. Both behaviours occur in the same nominal ("2 s") experiment, so a
short-budget comparison mixes "converged early" with "time-limited" runs unless
`MAX_TRIALS` is fixed. All AT cells use `MAX_TRIALS = 10^7`.

Artefact: `data/exhaustive_b2_s1__maxTrials_eq_n_SUPERSEDED/` (one instance, the
default-protocol version of the same design).

## 2. Budget overruns are component-dependent

The budget is checked only between trials. With `TIME_LIMIT = 2`, the measured
wall time is 2.01 s for 96 % of the 384 cells but reaches **8.33 s** for a few
(one 5-opt trial can cost seconds). The overshoot is not noise: it is produced by
specific configurations (deep move + patching). Reporting only the mean budget is
therefore not enough for an equal-budget claim; report the wall-time distribution
(AT files `wall_s` in every `meta.json`).

## 3. The short-budget DNF is the same phenomenon as E4-LS-004, with a different mechanism

E4-LS-004 states that LKH either runs 0 trials or the full `MaxTrials`, and cites a
deadline `StartTime + 0.2(T−0.2) + T` set at the end of preprocessing at
`ReadProblem.c:755`. In the vendored tree that line is the patching clamp
(`if (PatchingA > 1 && PatchingA >= PatchingC)`), there is no `TimeLimit` code in
`ReadProblem.c` at all, and `StartTime` is assigned once at `LKHmain.c:20`.
Observed here: with the default protocol fl1400 at 2 s executes **6** trials
(neither 0 nor 1400), which the "0 or MaxTrials" statement does not cover.
Flagged to the Lead for a second check; not propagated to the KB by this route
(charter: an integrity alarm needs an independent reproduction).

## 4. What an attribution actually costs (measured, not modelled)

Replay of the three designs on the *measured* 2 s game (64-coalition truth,
200 repetitions, RMSE in ppm per component):

| design | game evals | mean RMSE | max error |
|---|---:|---:|---:|
| coalition, 8 draws/component | 96 | 683 | 2369 |
| coalition, 24 | 288 | 523 | 1643 |
| stratified, 8 | 96 | 575 | 1786 |
| stratified, 24 | 288 | **232** | 970 |
| stratified, 48 | 576 | 160 | 592 |
| permutation, 4 perms | 22 | 1023 | 3545 |
| permutation, 8 | 42 | 726 | 2782 |
| permutation, 16 | 82 | 495 | 1800 |

One game evaluation = one run per cell (6 runs = 12 s at a 2 s budget, 3 runs =
30 s at a 10 s budget). So **an attribution good to ±230 ppm per component costs
288 × 12 s ≈ 58 min at 2 s** on 6 instances — the whole route budget for one
number. This is why the 2 s pass is exhaustive (64 evals is cheaper than sampling
it) and the 10 s pass is sampled.

Equal-evaluation comparison at ~96 evals: stratified 575 < coalition 683, and
permutation reaches 495 at 82 evals — i.e. **the ranking of T4-AT-001 (stratified
best) does not transfer to this game**: the real game is a threshold function of
the configuration, not coalition-linear, and permutation sampling's cheaper draws
win. T4-AT-001 remains correct for coalition-linear games (proved and
MC-verified); its corollary is *not* a safe default for a real solver game.

## 5. Reproducibility floor

Two configurations that differ only in a parameter that is provably never read
(`R4_ASCENT_FRAC` when `CANDIDATE_SET_TYPE = QUADRANT`) give gaps that differ by
median 14 ppm and at most 141 ppm. Time-limited LKH runs are therefore not
reproducible to better than ~10⁻⁴ relative at 2 s on this host; any claimed
component effect below that per cell is invisible.
