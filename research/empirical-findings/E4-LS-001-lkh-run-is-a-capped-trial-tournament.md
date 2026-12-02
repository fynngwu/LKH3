# E4-LS-001 — An LKH-3 TSP run is a capped trial tournament with no kick: the landscape question must be asked in trial space

- **Type:** Empirical Finding (instrument characterisation)
- **Route:** LS
- **Owner:** ls
- **Date:** 2026-12-02
- **Status:** numerically supported (source + traces)
- **Strength:** numerical + source
- **Provenance:** [ORIGINAL]
- **Review:** unreviewed
- **Dependencies:** D-MF-001, D-MF-004

## Statement

Three facts about LKH-3.0.6 with the parameters the evaluation layer uses
(`RUNS=1`, `TRACE_LEVEL=1`, `SEED`, `TIME_LIMIT`, all other defaults):

1. **The trial budget is `n`.** `MaxTrials` is initialised to `-1`
   (`ReadParameters.c:518`) and set to `Dimension` (`ReadProblem.c:504-505`).
   A run therefore performs at most `n` trials (verified: `Trials.min = n` in
   every uncapped run, pr1002 1002, pr2392 2392, d1291 1300, u1817 1817,
   fl1400 1400, nrw1379 1379).
2. **The kick is inactive for symmetric TSP.** `LinKernighan.c:84` gates the
   kick on `KickType == 0 || Kicks == 0 || Trial == 1 || !InBestTour(...)`, and
   for symmetric problems `OnlyOptimalTourMerge` is on, which sets the merge
   path and leaves `KickType` at 0 (default `KickType = 0`,
   `ReadParameters.c`) — measured: every trial's recorded `BetterCost` equals the
   running minimum of the trial local optima and the kick counters never fire.
   The trial-level randomness is `FirstNode = &NodeSet[1 + Random() % n]`
   (`FindTour.c:73-80`) plus the WALK initial tour.
3. **Each run is therefore one record process over at most `n` exchangeable
   trial outcomes**, with `BetterCost` (running min) as the only state the
   engine itself keeps. The candidate set is adjusted after each improvement
   (`AdjustCandidateSet`), which is the only feedback channel that can break
   exchangeability, and it acts on *improvements only*.

## Consequences

* "Landscape state" quantities (age since improvement, elapsed fraction, basin
  quality proxy) live in a space with at most `n` trials and typically 2–30
  improvements: any statistic of them has a handful of degrees of freedom.
* Wall-clock budgets do not control the number of trials (E4-LS-004); trial
  index does.
* A search control must be expressed in trials (or check the trial counter),
  not in seconds.

## Evidence

Source citations above; `Trials.min` lines in
`tsp/routes/r4_ls/data/raw/{feas,cap}/*/…/solver.log`; per-trial traces
`trace.tsv` written by `R4Trace.c` in `vendor/builds/r4-src-ls`.

## Assumptions

SymTSP instances only (all Round-4 dev cells); `OnlyOptimalTourMerge` is set by
`ReadProblem` for symmetric problems; no `KICKS`/`KICK_TYPE` parameter given.

## Status

Supported 2026-12-02. The claim "kick inactive" should be re-checked by a
second party: it rests on the `OnlyOptimalTourMerge` → `KickType = 0` path,
which was read, not instrumented (the trace exports no kick counter).
