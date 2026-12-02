# E4-PF-001 — Path-turn filter in LKH's k-opt: rejection rates, shadow equivalence, and a 10 s single-seed A/B

- **Type:** Empirical Finding
- **Route:** PF
- **Owner:** route-pf (Round 4)
- **Date:** 2026-12-02
- **Status:** numerically-supported (single seed per cell; NOT a comparison claim)
- **Strength:** numerical; the counters are exact, the cost differences are noise-limited
- **Provenance:** [ORIGINAL]
- **Review:** unreviewed
- **Dependencies:** [ALG4-PF-001](../algorithms/ALG4-PF-001-path-turn-filter.md)
  (the instrument), [L4-PF-001](../lemmas/L4-PF-001-turn-price-collapse-and-angle-convention.md),
  [T4-PF-002](../theorems/T4-PF-002-sound-turn-filters-are-inert.md),
  `research/solver-discovery/experiments/patches/0003-r4-pf-turn-filter.diff`

## Statement

The path-turn filter of ALG4-PF-001 was implemented in LKH-3.0.6's default
5-opt engine (`Best5OptMove.c`, levels 1–2) and in the generic k-opt engine
(`BestKOptMove.c`), with three threshold modes and a shadow mode, and measured
on two dev instances at 100 trials (seed 1, serial, load 2.5–3.8). Six facts.

1. **Identity gate [gate].** With `R4_TURN_LAMBDA = 0` the build is
   behaviourally identical to the reference: same tour *node order* on
   pr1002 and a280, seeds 1–2, `MAX_TRIALS = 100`, as
   `vendor/lkh3-official/LKH` and `vendor/builds/r4-src/LKH`
   (tour sha1 `62ed05eeec2e…` on pr1002 both seeds). A non-TSP smoke test
   (`whizzkids96.atsp`, filter armed) exits 0.
2. **Sound arm is inert in situ [T4-PF-002 confirmation].** `R4_TURN_MODE = 3`
   (`a + c + g > L_cur`, the unique optimality-preserving threshold): **0
   rejections** in 109,687 (pr1002) and 3,006,012 (d1291) level-1/2 extension
   tests, with the control's exact cost and wall time (259045 / 50901;
   0.88 s / 3.58 s vs 0.96 s / 3.66 s).
3. **Shadow mode is inert [instrument check].** `R4_TURN_SHADOW = 1` counts but
   never rejects: tours identical to the control on both instances
   (`62ed05eeec2e…`, `c611d63ab0…`), wall time within 3 % of the control, so the
   counters below are measured *on the control trajectory*.
4. **Rejection rates (θ = R4_TURN_LAMBDA).** Fraction of gain-positive
   extensions the filter refuses:

   | arm | pr1002 (n=1002) | d1291 (n=1291) |
   |---|---:|---:|
   | mode 1 (`a + c > θ·2L/n`), θ=1 | 47.7 % | 65.7 % |
   | mode 1, θ=2 | 0.37 % | 15.9 % |
   | mode 1, θ=4 | 0.09 % | 1.1 % |
   | mode 2 (`δ > θ·δ̄`), θ=1 | 66.6 % | 69.0 % |
   | mode 2, θ=2 | 0.38 % | 56.5 % |
   | mode 2, θ=4 | 0.04 % | 19.2 % |
   | mode 2, θ=8 | 0.0 % | 1.0 % |
   | **shadow, mode 2, θ=1 (control trajectory)** | **59.7 %** | **85.6 %** |

   Every refused extension is one LKH's own positive-gain criterion had already
   admitted (`n_rej_pos = n_rej` in every arm), so the filter has **no headroom
   against dead continuations**: it removes gain-positive continuations only.
   The rate is strongly instance-dependent (d1291 needs θ ≥ 8 to stop firing).
5. **Cost effect at fixed 100 trials is noise.** pr1002: 259045 (control),
   259092, 259045, 259051, 259048, 259048, 259045 over the arms (±181 ppm);
   d1291: 50901 (control), 50845…51234 (5.9·10⁻⁴ … 8.5·10⁻³ spread). The
   single-seed spread of the *same* arm family exceeds any mean effect.
6. **Per-trial work is what the filter changes.** d1291: level-1/2 extension
   tests per 100 trials fall from 3.01·10⁶ to 0.34·10⁶ (θ=1, mode 2) and wall
   time from **3.66 s to 1.43 s (2.6×)**; pr1002 moves the other way
   (109 687 → 230 186 tests, 0.96 s → 1.11 s). The mechanism is therefore a
   *compute* lever on instances with many surviving gain-positive extensions,
   not a tour-quality lever. At 10 s this shows up directly as
   1 292 vs 731 trials on d1291 and 418 vs 856 on pr2392 (see the table below):
   **the sign of the compute effect is instance-dependent, and it is the only
   effect large enough to matter.**

### Exploratory 10 s A/B (single seed, 4 dev cells — direction only, not evidence)

`vendor/builds/r4-pf/LKH`, `TIME_LIMIT = 10`, `SEED = 1`, mode 2, θ=1, serial:

| cell | control (λ=0) | filter (λ=1) | Δ | Δppm | trials in 10 s (ctl → flt) | last improving trial (ctl → flt) |
|---|---:|---:|---:|---:|---|---|
| d1291@10 s | 50801 | 50801 | 0 | 0 | 731 → **1 292 (1.77×)** | 3.92 s → **1.93 s** |
| nrw1379@10 s | 56643 | 56639 | −4 | −71 | — | — |
| fl1400@10 s | 20164 | 20167 | +3 | +149 | — | — |
| pr2392@10 s | 378032 | 379106 | +1074 | +2841 | 856 → **418 (0.49×)** | 7.39 s → 7.93 s |

Mean Δppm = **+730 ppm (worse)**. The trial-count column is the mechanism: on
d1291 the filter buys 1.77× the trials and reaches its last improvement at half
the time (both arms end at the optimum, so the gain is time-to-quality, not
cost); on pr2392 it *halves* the trials and loses 2 841 ppm. The sign of the
compute effect is instance-dependent, and its size (0.49×–1.77×) is larger than
any cost effect measured at fixed trials.

### Offline: how much of an *optimal* tour does the filter refuse?

Fraction of the vertices of the reference optimal tour rejected
(`tsp/routes/r4_pf/data/filter_grid.json`):

| instance | m1 θ=1 | m1 θ=2 | m1 θ=4 | m2 θ=1 | m2 θ=2 | m3 (sound) |
|---|---:|---:|---:|---:|---:|---:|
| eil51 | 45.1 % | 0 | 0 | 2.0 % | 0 | 0 |
| ch150 | 42.7 % | 2.0 % | 0 | 0 | 0 | 0 |
| a280 | 31.1 % | 1.1 % | 0 | 0.7 % | 0 | 0 |
| att532 | 37.2 % | 8.8 % | 0 | 2.1 % | 0.4 % | 0 |
| pr1002 | 35.0 % | 4.5 % | 0.4 % | 1.0 % | 0 | 0 |
| d1291 | 27.0 % | 6.6 % | 0.5 % | 0.3 % | 0.1 % | 0 |

So the only setting that leaves the optimum essentially untouched
(mode 2, θ ≥ 2) fires on 0.0–0.4 % of search extensions on pr1002 — i.e. it is
then inert; and the settings that fire (θ=1) refuse a third of the optimal
tour's own vertex structures in mode 1.

## Assumptions

Binary `vendor/builds/r4-pf/LKH`, sha256 `431b51c8…` (rebuilt after the unit
fix; identity gate re-passed). Parameters, per-cell `run.par`, `trials.csv`,
`turn.csv`, `solver.log`, `meta.json` under `tsp/routes/r4_pf/data/`. Costs are
`check_tour`-verified with the harness's independent distance implementation.

## Motivation

Route PF's charter demands the rejection statistics *before* any quality claim.
They are the decisive part of the result: they show that the filter's firing set
is a subset of the gain-positive set (no free pruning), that the sound arm is
empty, and that the only arms that fire are the ones that fight the optimum.

## Evidence

- `tsp/routes/r4_pf/run_pf.py` (driver), `turn.py` / `convention.py` /
  `grid.py` (offline math and θ-grid), `data/filter_grid.json`,
  `data/identity_check.json`, `data/p4_lam*`, `data/shadow_lam1_m2`,
  `data/x10s_{ctl,flt}`, `data/gate*`.
- Repro: `.venv/bin/python tsp/routes/r4_pf/run_pf.py --binary
  vendor/builds/r4-pf/LKH --out <dir> --instances pr1002 d1291
  --cells trials:100 --seeds 1 --extra R4_TURN_LAMBDA=1 R4_TURN_MODE=2
  R4_TURN_STATS="{dir}/turn.csv"`.

## What this does NOT show

It is not a comparison claim: one seed, four cells, no interleaving, no queue
submission. The pre-registered equal-budget test is
`research/agents/R4/pf/PREREG.md`.
