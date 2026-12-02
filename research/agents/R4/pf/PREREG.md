# PREREG — Route PF equal-budget test (path-turn filter, R4_TURN_LAMBDA)

Filed 2026-12-02 19:35 Asia/Shanghai, **before** any multi-seed / interleaved run.
Submitted to the Lead for the measurement queue. Route PF is NOT running the
comparison itself.

## Candidate

`ALG4-PF-001` — the path-turn filter inside LKH's k-opt extension, applied in
the default 5-opt engine at extension levels 1 and 2 and in `BestKOptMoveRec`.

- Binary: `vendor/builds/r4-pf/LKH`, sha256
  `431b51c81e2b11a8fd6080a7fd8e09665d46fcef8e5a3a62490d1a8303311867`
  (patch [0003-r4-pf-turn-filter.diff](../../../solver-discovery/experiments/patches/0003-r4-pf-turn-filter.diff),
  applied on `vendor/builds/r4-src`).
- Arms (identical binary, parameters only):
  - **A = control**: `R4_TURN_LAMBDA = 0` (reference behaviour; identity-gated:
    same tour node order as `vendor/lkh3-official/LKH` on pr1002 and a280,
    seeds 1–2, `MAX_TRIALS = 100`).
  - **B = primary**: `R4_TURN_LAMBDA = 1`, `R4_TURN_MODE = 2`
    (reject when `δ > 1·δ̄`, `δ̄` = mean turn price of the incumbent; the
    turn-aware form, the only mode-2 arm with teeth on both probed instances).
  - **C = secondary**: `R4_TURN_LAMBDA = 2`, `R4_TURN_MODE = 2` (weaker form;
    expected inert on pr1002: 0.38 % of extensions).

## Cells, budgets, seeds

Dev split only (`research/solver-discovery/evaluation/suites.json`), wall budget
**10 s** (`TIME_LIMIT = 10`, so preprocessing counts), all 9 dev cells:
pr1002, d1291, nrw1379, fl1400, d1655, pr2392 (TSPLIB) and u_r4_dev1,
c_r4_dev1, g_r4_dev1 (generated, seed ledger in
`research/agents/R4/ev/data/generated_ledger.json`).
Seeds 1, 2, 3; arms interleaved A/B/C/A/B/C per cell (EV protocol, serial,
`taskset`-pinned, load and digests recorded). 81 runs ≈ 15 min.

## Primary prediction (the one the decision rides on)

**P1.** Mean gap improvement of arm B over arm A at 10 s, over the 9 dev cells,
**≥ +100 ppm** (ppm = `(cost_A − cost_B)/cost_A × 10⁶` per cell, cost from the
timestamped tour-evidence trace, EV v2.1 rules; DNF cells reported, never
dropped), with **no uniform-family cell** (`u_r4_dev1`, `g_r4_dev1`, pr1002)
worse than **−50 ppm**.

**Falsifier.** Mean **< +50 ppm** ⇒ the mechanism is inert at equal budget and
is reported as a sound negative result.

## The prior I am recording at the same time (dishonest to hide it)

P1 is the charter's bar, not my belief. From L4-PF-001, T4-PF-002 and
E4-PF-001 — all produced before this filing — I predict **P1 fails**:

- **(1) The literal test is not geometric.** `g + δ ≡ a + c` (L4-PF-001 §1), so
  "chord + deficiency > Λ" is identically a two-leg-length test; only the
  `δ`-alone form (arm B) carries angular information. [PROVEN]
- **(2) The sound form is inert.** `a+c+g ≤ L` can fire only when `n < 3C`;
  measured margin `n/(3C) = 8.7 … 40`, and the engine recorded 0 rejections in
  3.1·10⁶ extension tests. [PROVEN + EMPIRICAL]
- **(3) Redundancy, not headroom.** At θ=1 the filter refuses 60–86 % of
  *gain-positive* extensions (shadow mode, control trajectory), yet fixed-trial
  cost moves by ≤ ±200 ppm on pr1002 and ±0.85 % on d1291 — LKH's k-opt
  extension tree is redundant, so removing it does not change the tour it finds.
  [EMPIRICAL, single seed]
- **(4) The only measured channel is compute.** d1291: 3.01·10⁶ → 0.34·10⁶
  extension tests per 100 trials, wall 3.66 s → 1.43 s (2.6×); pr1002 moves the
  other way (0.96 s → 1.11 s). [EMPIRICAL, single seed]

So my prior is `|mean| < 50 ppm` (falsifier triggers) with a possible
*time-to-quality* win on high-extension-count cells. If that is what the queue
finds, the honest conclusion is: **k-opt extension redundancy is not a quality
bottleneck**, and the mechanism should be filed as a compute lever, not a
solver improvement.

## Secondary predictions (separately falsifiable, not part of P1)

**P2 (compute).** Arm B completes **1.5–2.5×** the trials of arm A in 10 s on
cells whose control runs show > 10⁵ gain-positive extensions per second
(d1291 measured at 3.0·10⁶/100 trials ≈ 8·10⁵/s), and **0.8–1.2×** on pr1002.

**P3 (time-to-quality).** On cells where arm A reaches the reference optimum
within 10 s (`STOP_AT_OPTIMUM = YES`), arm B reaches it at **≤ 0.75×** of arm A's
last-improvement time (already observed at seed 1: d1291 1 292 vs 731 trials in
10 s, last improving trial at 1.93 s vs 3.92 s).

**P4 (risk, and the failure mode I expect on the strong cells).** On cells where
the *control* reaches the reference optimum inside the budget, arm B's final
cost is **weakly worse** (already observed at seed 1: pr2392 378032 → 379106,
+2 841 ppm, with 418 vs 856 trials in 10 s). If P4 reproduces on ≥ 3 seeds the
mechanism must not be promoted on such cells at all.

## What would change my mind

A mean ≥ +100 ppm on the 9 cells with non-negative uniform cells would refute
the derivation-based prior and would have to be explained by the compute channel
(3) rather than by turn geometry — i.e. the mechanism would be a *trial-count*
win, and the same win should be obtainable by cheaper preprocessing (route DU's
finding) without any geometric filter. In that case I ask that the gain be
attributed to trial count, not to the filter's geometry.

## Reporting contract

As in `evaluation/README.md` §5: per-cell table with `cost_at_budget` and final
verified cost, DNF stratification, paired mean relative difference with
bootstrap CI and sign test, wins/losses, load, digests, and the exact `run.par`
of every cell. `R4_TURN_STATS` per cell gives `n_ext/n_rej` so the firing rate
of every cell is auditable.
