# ALG4-PF-001 — Path-turn filter for k-opt extension (R4_TURN_LAMBDA)

- **Type:** Algorithm / instrument
- **Route:** PF
- **Owner:** route-pf (Round 4)
- **Date:** 2026-12-02
- **Status:** implemented (default off), identity-gated, measured once
- **Strength:** working code + measurements; the mechanism is NOT promoted
- **Provenance:** [ORIGINAL] implementation of the mechanism assigned to route PF
- **Review:** unreviewed
- **Dependencies:** `vendor/builds/r4-pf` (copy of `vendor/builds/r4-src`),
  [0003-r4-pf-turn-filter.diff](../../solver-discovery/experiments/patches/0003-r4-pf-turn-filter.diff),
  [L4-PF-001](../lemmas/L4-PF-001-turn-price-collapse-and-angle-convention.md),
  [T4-PF-002](../theorems/T4-PF-002-sound-turn-filters-are-inert.md),
  [E4-PF-001](../empirical-findings/E4-PF-001-turn-filter-instrumentation-and-rates.md)

## Placement

The filter fires where a k-opt candidate pair is extended: in the default
5-opt engine at level 1 (`Best5OptMove.c` — the pair `(t1,t2)` extended to `t3`)
and level 2 (`(t3,t4)` extended to `t5`), and in the generic engine at the single
extension site of `BestKOptMoveRec` (which covers every k). At an extension the
new tour contains the path `p – j – q` where `q = t3` (the candidate) and `p` is
the node that stays adjacent to `j` in the new tour:

    level 1:  p = the tour neighbour of t2 other than t1   (R4TurnOther)
    level k>1 (generic):  p = t[2k-3]  (the edge just added)
    level 2 (5-opt):  p = the tour neighbour of t4 other than t3

so `a = C(p,j)`, `c = C(j,q)`, `g = C(p,q)`, `δ = a + c − g`, and the test is
O(1) (three cached distance lookups).

## Parameters (all default-off; disabled build is the reference build)

| parameter | meaning |
|---|---|
| `R4_TURN_LAMBDA = θ` | `0` = off (reference behaviour). Otherwise the threshold multiplier on the identity scale `2L/n` (`Λ = θ·2L/n`). |
| `R4_TURN_MODE` | `1` = reject if `g + δ > Λ` (i.e. `a + c > Λ`; the literal assigned form, L4-PF-001 §1); `2` = reject if `δ > θ·δ̄` (turn-aware); `3` = reject if `a + c + g > L_cur` (the sound threshold, L4-PF-001 §3). |
| `R4_TURN_SHADOW = 1` | count rejections, never reject (instrument mode; verified inert). |
| `R4_TURN_STATS = file` | per-trial CSV `trial,time_s,cost,n_ext,n_ext_pos,n_rej,n_rej_pos` (cumulative counters). |

`L`, and the scales `2L/n = mean(g+δ)` and `δ̄ = mean δ`, are measured once per
trial by `R4TurnScan()` from the incumbent tour **in `C()` units**
(`R4_TURN_DISABLED` costs nothing: the scan is skipped and the reject test
short-circuits). The scan is lazy — it runs at the trial's first extension,
because LKH's `PRED`/`SUC` macros dereference segment `Parent` pointers that are
only initialised inside `LinKernighan`.

## What the filter preserves

- Mode 3 is **sound** (never removes a triple of any tour shorter than the
  incumbent) and **inert** (T4-PF-002: it can fire only if `n < 3C`).
- Modes 1 and 2 are **heuristic**: the optimal tour may contain a vertex above
  `θ` times the mean, and then the filter can exclude it. The only bound is the
  counting bound `#{i : δ_i > θ δ̄} ≤ n/θ` (Markov). There is no cost bound.
- Modes 1 and 2 never *add* tours, so a run with the filter on can only lose
  reachability; the measurements (E4-PF-001) show it also loses nothing
  measurable on cost at fixed trials, and changes per-trial work by
  0.4–2.6× depending on the instance.

## Cost

One `double` comparison and three `C()` lookups per tested extension, plus one
`O(n)` tour scan per trial (only when `θ > 0`). Measured overhead at `θ=0`:
none (identity gate). At `θ=1` the counter increments add ≈ 3 % to a d1291
trial even when nothing is rejected.

## Known trap (recorded for the next route)

LKH's `Cost` is **not** in `C()` units: for `pr1002`/`d1291`
(`Precision = 100`) it is the sum of scaled `C()` values initially and a
`Precision`-free number after the first improvement. Deriving `Λ` from `Cost`
therefore produced a 100×-wrong threshold (99.96 % rejections) in the first
build; the fix is to scan the tour and measure the scale in `C()` units, which
is unit-safe by construction. Any future mechanism using `L` in this code base
must do the same.

## Build / repro

```bash
cd vendor/builds/r4-pf/SRC && make          # 2 s; 155 objects; binary ../LKH
sha256sum ../LKH                            # 431b51c8… (see PREREG)
.venv/bin/python tsp/routes/r4_pf/run_pf.py --binary vendor/builds/r4-pf/LKH \
  --out tsp/routes/r4_pf/data/x --instances pr1002 d1291 --cells trials:100 --seeds 1 \
  --extra R4_TURN_LAMBDA=1 R4_TURN_MODE=2 R4_TURN_STATS="{dir}/turn.csv"
```
