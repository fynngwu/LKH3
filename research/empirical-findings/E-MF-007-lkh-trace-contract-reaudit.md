# E-MF-007 — LKH trace re-audit: actual trial labels, dropped stars, and the time-cap mismatch

- **Type:** Empirical Finding
- **Route:** M-F
- **Owner:** MF (Round 3)
- **Date:** 2026-12-02
- **Status:** numerically-supported
- **Strength:** numerical
- **Provenance:** [ORIGINAL] Route-scoped reproduction against retained logs and a bounded, generated trace-format probe. No general parser or solver novelty claimed.
- **Review:** unreviewed
- **Dependencies:** E-MF-002 (corrected), E-MF-001 and C-MF-001 (prior hazard evidence void), D-MF-001 (clock); primary code FindTour.c and StatusReport.c.

## Statement

For the tested scalar symmetric TSP build/run mode, actual trial-end lines in a `TRACE_LEVEL=2`, `RUNS=1` trace are `* t: Cost = …` on strict new incumbents and **two spaces then** `t: Cost = …` on other trials. `t` is the trial-loop index, including trial 1. Unnumbered intra-trial lines and `Run 1:` summary lines are not trial completions. Level 1 is not a complete trace. The archived [`haz2_run.py`](<../../tsp/routes/mf_info/src/haz2_run.py>) regex requires a digit immediately following `*`: it drops **improving** rows, not flat rows. The audited literals in [`gen_traces.py`](<../../tsp/routes/mf_info/src/gen_traces.py>) match both forms on the retained log, contrary to the Round 2 diagnosis. The earlier block-1 hazard numbers are still not reinstated: data/script provenance and the same-trial gap leakage are unresolved.

## Assumptions

Specific vendored 3.x executable, plain scalar costs (not penalty/cost compound format), single unmerged run per process, supplied header and completed-trial log lines. No blanket guarantee for other binaries, modes, unfinished logs, levels or consumers. A cap on trials is not an exogenous horizon if runs can exit earlier with outcome-dependent selection.

## Motivation

A complete trace must be established before survival denominators, record permutations, or causal features can be trusted.

## Derivation

[`FindTour.c`](<../../vendor/lkh3-official/SRC/FindTour.c#L51-L108>) prints `Trial` after LK and possible merge, when an incumbent improves or at level ≥2 for others; the time-limit check is **before** that trial starts. [`StatusReport.c`](<../../vendor/lkh3-official/SRC/StatusReport.c#L19-L27>) stamps elapsed time from the supplied `EntryTime`; for a `FindTour` summary line this is elapsed from entry into `FindTour`, read near reporting after the search/merge. Do not conflate this with intra-trial report timestamps or certified external wall timestamps. At a time-cap break, the loop variable already names the next, **unattempted** trial; an archived example shows the summary exceeds completed trials by one. A run may also be bypassed by preprocessing (`Norm==0` in [`LKHmain.c`](<../../vendor/lkh3-official/SRC/LKHmain.c#L52-L78>)); checking lengths alone is insufficient.

Use a narrow fixed-horizon acceptance gate: single intended run, explicit `MAX_TRIALS`, `STOP_AT_OPTIMUM=NO`, no time-cut or unexpected termination, complete ordered ordinals `1,…,T`, star flags reconstructed independently from strict running minima of the scalar recorded costs, `Run 1:` final cost agrees with the minimum, and `Trials.min=T` for the fixed-trial mode. Existing [`decode_lkh_trace.py`](<../../tsp/routes/mf_info/src/decode_lkh_trace.py>) permissive extraction and count agree on the qualified archives; its equal-count flag alone does **not** implement that gate. Do not use the hazard CSV runner output as the acceptance source.

## Evidence

| source (seed 1) | complete trial lines | `Trials.min` | old `gen` flat + star | `haz2_run` matched |
|---|---:|---:|---:|---:|
| archived `u1k`, TRACE 2 | 1000 | 1000 | 996+4 | 996 |
| archived `pr2392`, TRACE 2 | 2392 | 2392 | 2383+9 | 2383 |
| archived `c1k`, TRACE 2 | 2000 | 2000 | 1993+7 | 1993 |
| archived `pcb3038`, TRACE 2, time-capped | 655 | 656 | 641+14 | 641 |
| fresh generated n=64, TRACE 1 | 1 (stars only) | 12 | 0+1 | 0 |
| same n=64, TRACE 2 | 12 | 12 | 11+1 | 11 |

Repro script [round3_trace_audit.py](<../../tsp/routes/mf_info/src/round3_trace_audit.py>) extracts literal legacy regexes via AST (does not rerun legacy collectors); independent grammar parser and record flags are compared to the existing raw decoder on all 40 included fixed-length logs. The tracked [haz3_runs.csv](<../../tsp/routes/mf_info/data/haz3_runs.csv#L1-L4>) and [haz3_traces.csv](<../../tsp/routes/mf_info/data/haz3_traces.csv#L1-L9>) demonstrate the drop/offset in the old export. [Compact output](<../../tsp/routes/mf_info/data/round3_trace_audit.json>) includes the executable hash. Raw archives are retained locally, ignored, not portable with git. The probe generates 64 integer Euclidean coordinates with Python `random.Random(1729)`, solver seed 1, DELAUNAY/IP100/5 candidates, `RUNS=1`, `MAX_TRIALS=12`, `STOP_AT_OPTIMUM=NO`, no reference inputs or tour outputs; only temporary input files are created under the MF route. Neither result measures solution quality.

```
taskset -c 12 env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B tsp/routes/mf_info/src/round3_trace_audit.py --probe vendor/lkh3-official/LKH
taskset -c 12 env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B tsp/routes/mf_info/src/round3_trace_audit.py --archive
```

## Counterexamples

`u1k/seed1`: locally retained lines 837/839 show `* 1:` and `  2:`. Its four stars are trials `1,4,16,561`, not ranks within an improvement-only list. `pcb3038/seed1`: last ordinal 655, then the time-limit notice, then summary 656. Neither example supports the old binary/source discrepancy story. Other consumers must be checked separately; for example a star-only event stream may be suitable as an incumbent stream but not as at-risk trial denominators.

## Status

2026-12-02 — numerically-supported for the tested build and scope. Legacy artifacts kept as audit evidence, not silently repaired. No shared parser was edited.

## Dependencies

E-MF-002 (superseded explanation), E-MF-008 (archive score audit); primary source listed in Derivation. The measured source/build agreement is not a build-provenance proof.

## Implications

Keep trace extraction, acceptance, observed risk sets and unobserved counterfactual trials separate. For `T` wall-censored, scoring only observed trials estimates an at-risk law, not in general the fixed-horizon law. A known stopping selection is replayable only under the information requirements of T-MF-001.

## Open Questions

V: rerun the format probe on an independently built binary. Confirm the archived mismatch or generate a controlled count mismatch without treating non-random censoring as an independent horizon. Lead/R1/R6 should audit their own parse consumers with matched trace levels and no blanket validity claim about performance columns.

## Review Notes

Pending V. The old regex bodies are retained for forensics; do not use them as new instrumentation without a validated gate.
