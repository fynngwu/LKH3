# K6-B7-013 — Receding-horizon (MPC-style) rolling-window local optimisation of the tour

- **Domain:** control theory / robotics
- **Route:** B7
- **Owner:** b7-robotics
- **Date:** 2026-12-04
- **Status:** deep-dive
- **Maturity:** production
- **Modules:** BUDGET, LOCAL, DECOMP
- **Scores:** gain=3 match=4 scope=4 overhead=2 difficulty=2 maturity=3 novelty=4 cheap=4 → priority=12
- **Sources:** Sources sought and NOT retrieved: the Mayne–Rawlings–Rao–Scokaert *Automatica* 2000 survey (no fetched copy). **No authoritative source for model-predictive control or ALNS was fetched this session**; all MPC/ALNS statements below are `[LIT-UNVERIFIED]` with no numbers. The record leans on the programme's own measurements (R1, `E5-A5-003`, `E4-RE-002`) for every number.

## 1. Origin problem and history
[LIT-UNVERIFIED] Model predictive control optimises over a finite horizon, applies the first action, shifts the horizon, and re-plans; recursive feasibility requires a terminal constraint or sufficient horizon length. The routing analogue is rolling-horizon / adaptive LNS: destroy a contiguous or related region, repair it, accept/reject, repeat.

## 2. Core mechanism and data structure
Window W of tour positions of size w; solve the sub-tour optimally inside W with both boundary edges fixed; commit only the first block of size c < w; slide by c; repeat. The "first action" size c/w is the control horizon / prediction horizon ratio.

## 3. Why it wins
Why it might beat a full local search: each commit decision sees the interaction of w edges but pays only for w, so the amortised cost per decision is independent of n. The MPC theorem that matters is the *monotonicity* one: with fixed boundaries and an exactly solved window, the commit cannot worsen the tour if only improving windows are accepted — so the mechanism is safe, and the question is only whether it is *better* than a descent.

## 4. Complexity
Per window: exact DP `O(2^w w²)` for w ≤ 15, or 3-opt for larger w; commits `n/c` windows to cover the tour once.

## 5. Implementations
No implementation needed (the window solver exists in `tsp/mathtools/exact.py`).

## 6. Preconditions and known limitations
Requires windows with *meaningful content*: if the tour is a 2-opt optimum, most windows are optimal sub-tours and nothing happens. The probe (`D6-B7-001`) gives the size of that problem: after a kick the only improvable nodes are at the *ends* of the four pieces — 9–14 nodes, i.e. ≤ 2.8 windows of size 5. A rolling horizon over a *converged* tour would spend almost all windows on nothing.

## 7. TSP sub-problem match
`LOCAL` + `BUDGET`: it is the scheduling of an exact window solver; the *difference* from the closed exact-window-LNS line (`PRIOR_COVERAGE`, VLSI/EDA, 0 ppm) is that the window is anchored on the kick's cut points and is *re-solved as the tour moves* rather than once at a fixed position.

## 8. Transfer: whole algorithm or mechanism only
mechanism; the terminal-constraint theory does not transfer because there is no state to carry between windows other than the boundary edges (which is the terminal constraint, trivially satisfied).

## 9. Target instance families
Best where a kick leaves a few long pieces: `fnl4461`-type uniform instances (probe: 0.42 n dirty) and clustered instances where the kick's cuts land between clusters.

## 10. Integration with LKH or our stack
`LOCAL` inside `LinKernighan()`, invoked when a trial's cut points are known; or a standalone anytime solver on top of a tour file.

## 11. Expected gain and its source
[HYP] Source of gain: cheaper trials (the window solve replaces part of the descent) and, occasionally, a better commit than the greedy chain. Bracket: 0–0.5 % fewer node examinations per trial; tour quality 0–100 ppm. Falsified if a rolling-window pass over a 2-opt optimum finds < 1 improving window in 20 on 6 dev instances (this is E5-A5-003's null re-observed for windows).

## 12. Expected cost
Per window `O(2^w w²)`; with w = 12 and commit c = 4, ≈ (n/4) windows per sweep.

## 13. Minimal falsifiable experiment

| item | value |
|---|---|
| instrument | standalone: count improving windows in a rolling sweep over a kick+descent tour vs over the reference tour |
| instances | `pr1002`, `fnl4461` (probe harness) |
| control | the 30-move 2-opt descent |
| threshold | rolling windows beat 2-opt on `c_after` for ≥ 50 % of 32 seeds |
| cost | ≤ 20 min |


## 14. Prior TSP attempts
Closed: exact-window LNS (0 ppm, `PRIOR_COVERAGE`); `E5-A5-003` (exact nulls for the coarse residual); the probe's node counts show why (≤ 14 improvable nodes).

## 15. Risks and kill criteria
Screened to 'prototype only if K6-B7-004 is prototyped' — it is the same experiment with a different window anchor. Kill if windows are empty on a converged tour (likely).

## 16. Probe
No probe.
