# E-MF-002 — LKH-3 trial traces: what TRACE_LEVEL actually emits, and a decoder validated against `Trials.min` (instrument correction; block-1/2 hazard numbers are invalid)

> **Round 3 disposition (2026-12-02):** Retained and fresh logs contradict the line-grammar/no-first-trial and censoring diagnosis below. Use [E-MF-007](<../empirical-findings/E-MF-007-lkh-trace-contract-reaudit.md>); counts alone do not validate a complete fixed horizon.

- **Type:** Empirical Finding (instrument qualification)
- **Route:** M-F
- **Owner:** route-mf (permanent M-F owner, session 2026-12-01)
- **Date:** 2026-12-01
- **Status:** refuted (original line grammar and blanket acceptance test; scoped raw extraction still usable)
- **Strength:** numerical
- **Provenance:** [ORIGINAL] (LKH-3 behaviour established here by controlled runs; the `MAX_TRIALS` default and the `FindTour`/`StatusReport` print sites are in the vendored source `vendor/lkh3-official/SRC/`).
- **Review:** unreviewed
- **Dependencies:** D-MF-001 (improvement process — the object whose traces this record qualifies); supersedes the *data basis* of E-MF-001 numbers 1–2, C-MF-001(a)(b), and the block-2 "verified facts" 1–3.

## Statement

Instrument: `vendor/lkh3-official/LKH`, `RUNS=1`, `TRACE_LEVEL=2`, `MAX_TRIALS=m`,
`DELAUNAY`/`IP100`/`MAX_CANDIDATES=5`, one process pinned (`taskset -c 12`).

**(A) Trial print structure.** At `TRACE_LEVEL ≤ 2`, every trial `t ≤ m` prints
at least one line carrying a *trial ordinal* `r`:

| line form | when | carries |
|---|---|---|
| `* r: Cost = c, …, Time = s sec., <suffix>` | improving trial (`*` prefix) | ordinal, improvement flag |
| `  r: Cost = c, …` (LKH does not emit the two spaces for non-improving trials; the ordinal is printed directly after `* `/without prefix) | non-improving trial | ordinal |
| `Cost = c, …, Time = s sec.` | mid-run print (TRACE_LEVEL ≥ 3, and in trial 1 of the first run) | cost only, **no ordinal** |

**Correction (trace-level dependence, measured on R1's logs).** The table above is for
`TRACE_LEVEL = 2`. At `TRACE_LEVEL = 1` the ordinal is printed **only for improving
trials** (R1 u5k cells: 17–51 ordinal lines vs `Trials.avg` 414–1385), i.e. the number of
ordinal lines at level 1 is the *improvement* count; the `T == Trials.min` acceptance test
is only valid at level ≥ 2.

`r = D + 1` where `D` counts the previously **terminated** trials whose final
cost was below the current "best so far" (`FindTour.c:84-90`,
`StatusReport(...)`); hence `r = 1` **iff** the trial is an improvement.
Consequently:
- **trial 1 has no ordinal line in the first run** (no trial is terminated
  before it ends) — it is observable only through its mid-run prints or the
  `Run 1:` summary;
- the number of ordinal-carrying lines equals `Trials.min` from the summary
  block (verified, see Evidence).

**(B) The predecessor's traces are invalid as improvement traces.**
`data/traces.csv` (block 1, u1k/pcb3038/pr1002) and `plan_c1k` batch
(block 2, c1k) were produced by `src/gen_traces.py`, whose regexes require the
`* r:` or `  r:` form. Because (A) shows non-improving trials are printed
*without* the two-space prefix, those regexes match **only the ordinal lines**,
i.e. `traces.csv` contains T ≈ 4–7 rows per 1000-trial run, all of them
improvements, and the stored "trial index" is the *ordinal* `r` (1..6), not the
trial number. Measured: u1k seed 1 → 4 rows for `Trials.min = 1000`; c1k seed 1
→ 7 rows for 1000 (the row count equals the number of ordinal lines, i.e. the
improvement count — at `TRACE_LEVEL=2` that is what the regexes reach). **Every hazard, at-risk count, log-loss and waiting-time
statistic computed from those files — and therefore E-MF-001 items 1–2,
C-MF-001(a),(b), and the block-2 "verified facts" on decline and on
`t=1` — is unsupported and must be recomputed from the raw logs with a
validated decoder.** (The raw `solver.log` files are intact; only the parsing
is wrong.)

**(C) Decoder.** `tsp/routes/mf_info/src/decode_lkh_trace.py` (`RE_TRIAL`,
`RE_MID`) implements (A): `T = #ordinal lines`, `impr = 1 iff the ordinal line
of the trial carries the `*` prefix`, `t_sec` from the same line. It is
**accepted against `Trials.min`** on every log tested (Evidence).

## Assumptions

LKH-3 build at `vendor/lkh3-official/LKH` (binary newer than the vendored
sources: `LKH` 2026-11-29 vs `SRC/*.c` 2026-11-27 — the binary never prints
trial 1 of the first run even at `TRACE_LEVEL=3`, so (A) was established from
controlled runs, not from the source alone). TSPLIB `EUC_2D` Euclidean
instances, single run per process, `STOP_AT_OPTIMUM=NO` (LKH default is YES;
with `OPTIMUM` absent from the instance file, `Cost == Optimum` cannot
trigger and the observed trial counts match `MAX_TRIALS`).
`TIME_LIMIT` is checked only between trials (`FindTour.c:52`) — a run that hits
it is *censored at an arbitrary trial*, and `Trials.min` proves it.

## Motivation

EXT1-06 requires the a-causal estimator to be *reimplemented causally*. Before
any estimator can be validated, the trace itself must be qualified: a hazard
estimator fed a trace that contains only improvements has all at-risk
denominators missing. This record is the mandatory instrument step and it
retracts the numbers that violated it.

## Derivation

(i) `T = #ordinal lines` — each terminated trial prints exactly one line with
`r ≥ 1` and no other line carries an ordinal; `Trials.min` is LKH's own trial
counter and must equal the number of terminated trials. (ii) `impr ⇔ r = 1` —
`D` counts terminated trials whose final cost is below the current best, so an
improving trial is below every earlier trial's final cost while a non-improving
trial is below at most `D_max` of them; `r = 1` therefore means "no earlier
trial was better" (the exact successor relation is stated in the Controlled
check below, where both readings coincide because both compare against *final*
costs that decreased on improving trials). (iii) A parser whose pattern
requires a leading `* ` or two spaces can only match lines that LKH prints for
improving trials (`* `) — with the two-space form absent, non-improving lines
have no marker and are unreachable by any anchored pattern; hence the stored
traces contain ≤ #improvements rows.

## Evidence

**Controlled decoder check** (`MAX_TRIALS ∈ {1,2,5,12,40}` on `u1k`, seed 1,
`TRACE_LEVEL=2`; logs `/tmp/ctrl/o*.log`, reproducible with
`decode_lkh_trace.py <log>`):

| MAX_TRIALS | ordinal lines decoded | `Trials.min` | improvement lines |
|---:|---:|---:|---:|
| 1 | 1 | 1 | 1 |
| 2 | 2 | 2 | 1 |
| 5 | 5 | 5 | 2 |
| 12 | 12 | 12 | 2 |
| 40 | 40 | 40 | 3 |

`T == Trials.min` in every case. Additional logs accepted:
`pr2392` (TSPLIB, EA-style `pr2392.par`, 1 run, T=2 = `Trials.min` 2),
and the block-1/2 raw logs: `haz_u1k/u1k/seed1` T=1000 = 1000 (impr 4),
`haz_c1k/c1k/seed1` T=1000 = 1000 (impr 7),
`haz2_x1k/pr2392/seed1` T=2392 = 2392 (impr 9),
`haz_pcb3038/pcb3038/seed1` T=655 vs `Trials.min=656` — the run was killed by
`TIME_LIMIT` mid-trial (`*** Time limit exceeded ***`), so 655 completed trials
is the correct censored count.

**Predecessor traces** (the invalid artifacts, for the audit trail):
`tsp/routes/mf_info/data/traces.csv` — 8000 rows for 8×1000 c1k trials, all
`impr=1`, trial values 1..7 (ordinate, not index). Raw denominator evidence:
`grep -c '"^  [0-9]*: Cost' logs/haz_u1k/u1k/seed1/solver.log` = 0.

## Counterexamples

The source `SRC/FindTour.c:107` (`else if (TraceLevel >= 2) printff("  %d: ", ...)`)
predicts a two-space prefix for non-improving trials; the shipped binary
prints none. The *binary* governs the data, so (A) is stated for the binary and
the discrepancy is logged here. (An emulation compile of the vendored source
would be the clean fix; not done in this block.)

## Status

Numerically-supported (controlled, decoder accepted against LKH's own
`Trials.min`) 2026-12-01. Block-1/2 hazard numbers are **retracted as
unsupported**; their recomputation from raw logs is the next step.

## Dependencies

`vendor/lkh3-official/SRC/FindTour.c` (trial loop, `MAX_TRIALS` default = `DIMENSION`,
`TIME_LIMIT` check point, `StopAtOptimum`), `StatusReport.c`, `ReadProblem.c:505`.

## Implications

* No M-F hazard/survival/held-out-log-loss claim may be made from
  `data/traces.csv` or from any regex over LKH logs that does not check `T`
  against `Trials.min`. All such claims (E-MF-001 1–2, C-MF-001 (a),(b)) are
  invalid pending recomputation.
* Any downstream route that parses LKH `TRACE_LEVEL=1/2` output for
  improvement times (R1 anytime scheduling, R2, R6) is exposed to the same
  defect if its parser keys on the printed index; the check "T == Trials.min"
  is a one-line acceptance test.
* `MAX_TRIALS = DIMENSION` (the default) is why every 1000/1002/3038-node cell
  ended at exactly n trials; fixed-T cells must set `MAX_TRIALS` explicitly.

## Open Questions

1. Rebuild LKH from the vendored sources and confirm the print behaviour
   (one-line diff in `LinKernighan.c` expected)?
2. Does `TRACE_LEVEL=1` (`Run k:` lines only) carry enough to recover event
   times within a run? (No — trial-level resolution requires level 2.)
3. Recompute: hazard curves, at-risk denominators and the held-out log-loss
   comparison on the raw logs with the validated decoder (next step).

## Review Notes

—

## Correction history

- **2026-12-02.** “LKH does not emit the two spaces for non-improving trials”, “trial 1 has no ordinal line in the first run”, and “r = D + 1” fail on the retained/tested build. `r` is `Trial`, and u1k/1 yields 996 flats and 4 stars for `gen_traces`; `haz2_run` misses the *stars*. “the run was killed by TIME_LIMIT mid-trial” fails for pcb3038/1 (check before the next trial; 655 completed vs summary 656). “the number of ordinal-carrying lines equals Trials.min” needs verified complete fixed-T mode, not just trace level. See [E-MF-007](<../empirical-findings/E-MF-007-lkh-trace-contract-reaudit.md>) for replacement gate and reproducible counts. Prior denial of block-1 hazard claims remains; derived artifact provenance is not restored.
