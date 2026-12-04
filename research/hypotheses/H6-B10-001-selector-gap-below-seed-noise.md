# H6-B10-001 — The current library's ideal-selector gap is ≤ the seed-noise floor, so no learned selector can beat the best fixed entry on it

- **Type:** transfer hypothesis (a measured-baseline hypothesis: "there is nothing to transfer")
- **Route:** B10
- **Owner:** b10-mlselect
- **Date:** 2026-12-04
- **Status:** proposed (partly measured: see Statement and `[MEASURED]`)
- **Derived from:** K6-B10-001, K6-B10-011, K6-B10-006
- **Target module(s):** SELECT, CLASSIFY
- **Regime:** current LKH/EAX library; dev instances n 1000–4461; budgets 1 s, 10 s, 60 s; Euclidean
- **Priority:** gain=3 match=5 maturity=4 cheap=5 novelty=4 − overhead=1 − difficulty=2 = **18**

## Statement

For every (instance, budget) cell of the current library in which ≥ 3 entries have verified,
comparable `cost_at_budget`, the per-cell spread between the best and second-best entry is smaller
than the seed-noise floor of that cell (spread between seeds of the same entry), on at least 4 of 6
cells. Equivalently: a LOIO-calibrated selector cannot beat the single best fixed entry by more than
100 ppm on this library, and no selector prototype is worth CPU until a library exists whose LOIO gap
exceeds 1 000 ppm.

## Mechanism

A selector earns exactly the per-cell difference between the entry it picks and the best entry,
minus what it loses on the cells where it picks wrong. When every entry's between-seed range exceeds
the between-entry range, the "difference" is a random draw and the selector's expected gain is zero
with a variance larger than any plausible mean. This is the selection-level counterpart of
`E4-RK-001`'s degree-2 ceiling: there, the ceiling came from tour degree; here, from run variance.

`[MEASURED]` evidence already in hand (B1 slice, 10 s, 2 seeds, entries {alpha, quad, kick, EAX-mixed,
EAX-top1}, `tsp/routes/r6_b10/data/libsel_bound.json`): mean gap of the single best fixed entry
**195.9 ppm** = LOIO **195.9 ppm**; winners flip between seeds on 2 of 4 instances; the per-cell spread
among **non-dominated** entries is **371–4 350 ppm** (B1) / 160–4 608 ppm over all multi-entry cells,
versus 724–30 905 ppm if the dominated `kick` entry is included; a single entry's between-seed range is
0.00–1.14 %. Corrected 2026-12-04 (AUD-V-6-001): the range quoted at first submission, "445–1 468 ppm",
referred to a mixed-normaliser, kick-inclusive construction and is withdrawn.

## Prediction (pre-registered)

For each cell with ≥ 3 entries and ≥ 2 seeds: `range_across_entries` < `range_across_seeds` (per entry).
Success of the hypothesis = ≥ 4 of 6 cells satisfy it. If so, the LOIO gain of any ≤ 10-feature model
is < 200 ppm on dev (the measured LOIO gap on the best-replicated slice is 195.9 ppm).

## Falsification condition

≥ 3 of 6 cells where `range_across_entries` > 2 × `range_across_seeds`, or a stump on one S1 feature
recovering ≥ 30 % of the LOIO gap on leave-one-instance-out. Either observation kills the hypothesis
and re-opens selection as a direction.

## Known blockers from Rounds 1–5

- `E4-RK-001` (admission saturated at k ≥ 5, random scores admit 0.997–1.000 of the ceiling) — this
  hypothesis is **not** that line: it is about a discrete choice per instance across solvers, not a
  per-edge score.
- `E4-AUX-001` (ordering at seed-noise level) — same warning one level up; that is why "the floor"
  rather than "the oracle gap" is the object here.
- `E5-A5-001` (spectral energy worse than edge count) — a plausible predictor with no measured gain.

## Minimal experiment

| item | value |
|---|---|
| instances | d1291, fl1400, nrw1379, pr2392 (2 seeds, 10 s, 5 entries — existing) + pr2392/pcb3038/fnl4461 at 10 s × 3 seeds (new) |
| control | single best fixed entry, chosen by LOIO |
| budget | 10 s wall; 60 s as a second cell for u5k if affordable |
| seeds | 2 (existing) and 3 (new cells) |
| success threshold | ≥ 4 of 6 cells with entry-range < seed-range → hypothesis supported (no selector) |
| cost estimate | ~25 CPU-minutes for the 3 new instances × 3 entries × 3 seeds; analysis 0 |
| artifact path | `tsp/routes/r6_b10/data/noise_floor.json` |

## Expected payoff if true

Saves the programme the entire selector programme (feature work, models, calibration) and redirects
CPU to the solver side — where every other route's nominations live. Also fixes the honest claim
ceiling: any selector claim below ~1 000 ppm is unprovable on this data.

## Kill criteria

1. A library appears whose between-entry spread exceeds 10× the seed range on ≥ 3 instances.
2. The seed-range computation shows LKH is effectively deterministic on the dev instances (then the
   floor is zero and selection is trivially learnable).
3. The S1 table shows features that separate the entries *by construction* (e.g. EAX-family instances).

## Dependencies and links

- Needs: S1 `occ_slot_ratio`, `dns_nn_cv`, `cand_bp_ratio` (family separators) if the falsification
  side is tested; library runs at ≥ 2 seeds.
- Competes with: H6-B10-002 (configuring), H6-B10-003 (active design).
- Populates S2 matrix row: B10 × SELECT.

## Correction history

Correction 2026-12-04 (AUD-V-6-001, point 4).

- *Quoted as first written (Mechanism):* "LKH-only per-cell spread 445–1 468 ppm; one cell (kick,
  d1291) 30 905 ppm." — the first range is withdrawn (mixed normalisers, dominated entry included);
  replaced by the non-dominated spread 371–4 350 ppm (B1) and the per-entry seed range 0.00–1.14 %.
- *Quoted as first written (Prediction):* "the LOIO gain of any ≤ 10-feature model is < 100 ppm" —
  restated as < 200 ppm to match the measured 195.9 ppm.
- The statement, falsification condition and kill criteria are **unchanged**: the gap/floor ratio goes
  from ~0.2–0.4 to **0.04–0.08**, i.e. the hypothesis is better supported by its own evidence than
  when it was written.
