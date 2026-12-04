# K6-B9-012 — Spectral analysis of search trajectories (PPAR elbows) for stagnation prediction

- **Domain:** complex systems / evolutionary dynamics analysis
- **Route:** B9
- **Owner:** b9-statphys
- **Date:** 2026-12-04
- **Status:** profiled
- **Maturity:** research-frontier
- **Modules:** BUDGET, RESTART, SELECT
- **Scores:** gain=2 match=2 scope=2 overhead=3 difficulty=4 maturity=2 novelty=3 cheap=2 → priority=6
- **Sources:** none fetched in this session. The technique is recorded from memory only and appears in the domain report §9 as [LIT-UNVERIFIED]; no number, licence or algorithm detail is asserted here.

## 1. Origin problem and history
*[LIT-UNVERIFIED]* Box plots of the *progress* of a population optimiser (population improvement vs evaluations) have been analysed as a signal with a power spectral density; "elbow" features in the spectral evolution have been proposed as detectors of the shift from exploration to exploitation, and used to trigger restarts. Not fetched.

## 2. Core mechanism and data structure
Maintain a progress series p_e = best cost at evaluation e (or per trial); detrend, compute the power spectral density over a sliding window (FFT, window 32–128), track the periodogram shape; "elbow" = change point in the cumulative spectral entropy. Data: a ring buffer of the last W progress values.

## 3. Why it wins
*[HYP]* The claim would be that a change in the envelope's spectral content precedes stagnation by enough trials to reallocate budget. Against this: the programme's own measurement (`research/notes/mf-inf.md`, `C-MF-003`) shows improvements almost all land in the first part of a run (M-b: last improvement in the first 12–17 % of the budget on measured families), so stagnation is *early and terminal*, not a change point to be detected.

## 4. Complexity
O(W log W) per window update; memory O(W) per run.

## 5. Implementations
None verified or cited.

## 6. Preconditions and known limitations
Needs a non-trivial progress series; on the measured families the series is flat after the first trials (C-MF-003, M-b), so the spectrum is that of noise and any elbow is a null-model artefact (K6-B9-005).

## 7. TSP sub-problem match
RESTART/BUDGET (when to restart); it does not compute anything in the closed surfaces.

## 8. Transfer: whole algorithm or mechanism only
analogy-only.

## 9. Target instance families
Long anytime runs (60–300 s) with many improvements; not small budgets.

## 10. Integration with LKH or our stack
Offline post-processing of TRACE_LEVEL=2 streams; then a restart wrapper.

## 11. Expected gain and its source
*[HYP]* 0–0.2 %, through earlier restarts of hopeless runs.

## 12. Expected cost
Cheap (O(W) online).

## 13. Minimal falsifiable experiment
| item | value |
|---|---|
| instances | existing TRACE_LEVEL=2 logs (u1k, c1k, pr2392) |
| control | bag-replay null on shuffled trial order |
| treatment | spectral elbow trigger |
| budget | replayed |
| seeds | existing |
| success threshold | lead time ≥ 100 trials before the last improvement in ≥ 50 % of runs at AUC ≥ 0.6 |
| cost | ≤ 5 CPU-min (offline) |
| artifact | `tsp/routes/r6_b9/spectral/` |

## 14. Prior TSP attempts
None found. The in-programme analogue is `H6-B8-003` (two-time-scale quality EMA restart trigger) proposed by B8 this round; this record competes with it and should be merged or dropped by S2. **Not the same line as the closed restart work:** it is a *detector*, not an acceptance rule.

## 15. Risks and kill criteria
1. No lead time on replayed logs → close.
2. Lead time exists but only after the last improvement (the M-b structure) → useless, close.
3. The detector is a re-parameterised trigger already proposed by B8 (`H6-B8-003`) → merge.
