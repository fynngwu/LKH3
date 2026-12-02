# F4-LS-002 — Repeat detection: has this trial's outcome value been seen before?

- **Type:** Feature
- **Route:** LS
- **Date:** 2026-12-02
- **Status:** candidate (only M0-consistent non-clock signal; untested in a clean cell set)

## Definition

At the end of trial `t` with local-optimum cost `c_t`:
`rep_t = 1[ c_t ∈ {c_1, …, c_{t-1}} ]`, and its rate
`r_t = 1 − |{c_1..c_t}| / t`. Cost: one hash-set lookup per trial, O(1) amortised,
TSPLIB costs are integers (the engine already hashes tour costs,
`HashInsert(HTable, Hash, Cost)` in `FindTour.c`).

## Why it is the only surviving channel

Under exchangeable trials (M0) the future of a run depends on the past through
the current record's outcome class and `t` only. Every age/stall/progress
statistic is a function of `(t, record)` and therefore adds nothing
(T4-LS-001 (v), draft; E4-LS-003, draft). The *frequency* with which an outcome
value recurs is the one quantity that is not a function of `(t, record)` — it
reveals the shape of the outcome law (how many distinct basins, with what mass).

## Measured behaviour

In the cap runs (full `T_cap = n`) the number of distinct costs per run is large
(pr2392 ≈ 0 besides the record values: 13–17 distinct in 2392 trials, so
repeats are rare), i.e. the outcome law is spread over many attraction basins
and repeat detection is weak there. It becomes useful when the number of basins
is small relative to the trial budget — the regime where `rep_t` is not a
near-constant, which the dev cells do not hit.

## Prediction (pre-registered in O4-LS-001)

If a control triggers on `rep_t`, its marginal value over the clock must show
up as a positive Δ AUC of F4-LS-002 beyond F4-LS-001 — which the draft test of
E4-LS-003 did **not** find. So F4-LS-002 is a candidate, not an established
feature.
