# S3 — route brief (Round 6, wave 4): cheap prototypes of the funded hypotheses

This brief is a **template**. The Lead fills §"Funded hypotheses" after S2's
`research/transfer/TOP50_ROUND6.md` lands. Do not start before that section is
filled.

**Read first:** `AGENTS.md` §3, `research/ROUND6_CHARTER.md`,
`research/algorithm_eval_protocol.md`, `research/RESEARCH_STATE_ROUND6.md`,
`research/transfer/TOP50_ROUND6.md`, and the K6/H6 records you implement.

**Write scope:** `tsp/routes/r6_<name>/`, `research/empirical-findings/E6-*.md`,
`research/algorithms/ALG6-*.md`, `research/counterexamples/X6-*.md`,
`research/routes/S3/`. Do not commit.

## Funded hypotheses

_(filled by the Lead)_

## Rules for a Round-6 prototype

1. **Mechanism, not tuning.** The prototype implements the *mechanism* named in
   the hypothesis, in the smallest form that can fail. No parameter sweeps beyond
   the pre-registered values.
2. **Control is mandatory and must be matched.** Same instance, same budget, same
   seed set, mechanism disabled. For a budget-allocation mechanism the control is
   the uniform allocation with the same operation count; for a candidate-set
   mechanism the controls are (a) round-trip, (b) size-matched random, (c)
   same-size different construction.
3. **Pre-register before running.** Write the prediction into the H6 record
   (`## Prediction`) and the `ALG6` record *before* the first measurement. If you
   change the prediction afterwards, append a `## Correction history` section
   quoting the old sentence.
4. **No reference optima as input.** You may use published optima to *report* a
   gap after the run; never to stop, select or steer a run.
5. **Budget honesty.** Report preprocessing, feature extraction, selector time and
   coordination overhead separately. A mechanism that wins only by spending more
   time is not a win.
6. **Scale ladder.** n ∈ {60, 200, 1000} on synthetic families first; only then
   one harness dev instance (pr1002 or pr2392). Val only after a positive dev
   result. Test set stays frozen.
7. **Negative results are deliverables.** An `E6-*` record with a clean negative
   and its control is a success; delete nothing.
8. **Resource cap.** One process, `OMP_NUM_THREADS=1`, ≤ 25 CPU-minutes per
   prototype, ≤ 2 GB RSS. Timing runs serial and interleaved; note the host load.

## Deliverables per prototype

- `tsp/routes/r6_<name>/` — code + `selftest.py` checked against an independent
  quantity (not against a re-implementation of the same belief).
- `research/algorithms/ALG6-<...>.md` — mechanism, derivation chain from the K6
  IDs, controls, results table, honest scope.
- `research/empirical-findings/E6-<...>.md` — the measured numbers with the
  command that regenerates them and the artifact path.
- A 10-line summary in `research/routes/S3/REPORT.md`.
