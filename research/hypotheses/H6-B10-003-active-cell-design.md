# H6-B10-003 — Active cell design reaches the library's LOIO-gap estimate with ≤ 60 % of the runs of a full grid

- **Type:** transfer hypothesis (experimental design for the selector dataset)
- **Route:** B10
- **Owner:** b10-mlselect
- **Date:** 2026-12-04
- **Status:** proposed
- **Derived from:** K6-B10-016, K6-B10-001, K6-B10-011
- **Target module(s):** CLASSIFY, BUDGET
- **Regime:** dev only; existing library entries; 10 s budget; 2–3 seeds
- **Priority:** gain=2 match=4 maturity=4 cheap=5 novelty=4 − overhead=1 − difficulty=2 = **16**

## Statement

Starting from the current ragged library (`libsel_bound.json` coverage: 5 entries, cells missing for
most (instance, entry) pairs), an uncertainty-and-value-weighted batch of cells reaches a LOIO-gap
estimate within ±50 ppm of the exhaustive 2 × 2 × 5 grid using ≤ 60 % of that grid's runs.

## Mechanism

The information in a cell is the difference between the leading entries relative to the seed noise.
Cells where one entry is 10× worse carry zero information about the ranking; cells where two entries
are predicted to tie within the noise carry the maximum. Sampling the latter first is a classic
active-design argument; here it also directly attacks the library's raggedness (only 1 of 35 EAX cells
shares a cell with an LKH grid run).

`[MEASURED]` supporting fact: in the B1 slice the two leading entries differ by 8–471 ppm, while the
worst entry is 2 100–3 300 ppm behind — i.e. most of the cell's *range* is uninformative for a ranking
between the leaders.

## Prediction (pre-registered)

Metric: number of runs to reach an estimate of the LOIO gap (leave-one-instance-out, 5 entries) that
lies within ±50 ppm of the exhaustive estimate. Direction: designed ≤ 0.6 × exhaustive. Unit: run.

## Falsification condition

Designed run count > 0.8 × exhaustive run count, or the designed estimate is off by > 150 ppm from
exhaustive — either kills it (the model is not predictive enough to design with).

## Known blockers from Rounds 1–5

- `E4-AUX-001`/`E4-RK-001`: learned scores at seed-noise level. This hypothesis does not claim a better
  selection; it claims cheaper *estimation* of a quantity that is already near noise. If H6-B10-001
  holds, the design's value is to prove it cheaply rather than to find a gain.
- `r1sched` 1 s invalidity: never buy 1 s cells at n ≥ 5k.

## Minimal experiment

| item | value |
|---|---|
| instances | dev: pr2392, pcb3038, fnl4461 (+ existing d1291, fl1400, nrw1379) |
| control | exhaustive grid: 5 entries × 3 new instances × 2 budgets × 3 seeds |
| budget | 10 s (and 60 s as second rung if affordable) |
| seeds | 3 (so the top-2 comparison is above the floor) |
| success threshold | designed run count ≤ 0.6 × exhaustive, estimate within ±50 ppm |
| cost estimate | ≤ 45 CPU-minutes exhaustive; ≤ 30 designed |
| artifact path | `tsp/routes/r6_b10/data/design_batch.json` |

## Expected payoff if true

Makes every future selector question affordable: the same protocol answers "is there anything to
select" for a new library entry with half the runs. Given the programme's memory and CPU cap, buying
cells adaptively is a necessary competency before any selector is attempted at all.

## Kill criteria

1. The small model cannot rank the leading entries at all (prediction error > spread) → design has no signal.
2. The estimated `spread_ppm` changes more between seeds than between designs → buy seeds first, then
   design.
3. The exhaustive grid never happens (no budget) → the hypothesis cannot be tested; keep as a design
   rule only.

## Dependencies and links

- Needs: `K6-B10-001`'s pivot table; `K6-B10-011`'s floor.
- Feeds: H6-B10-001 (supplies the data that decides it) and H6-B10-002 (validation instances).
- Populates S2 matrix row: B10 × BUDGET.
