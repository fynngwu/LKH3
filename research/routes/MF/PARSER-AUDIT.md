# M-F parser audit — LKH `TRACE_LEVEL` consumers in the repo (requested by Lead, 2026-12-01)

> **Round 3 correction (2026-12-02):** “non-improving trials are printed bare” and “a large share of trials prints no ordinal at all” at level 2 are refuted for the retained/probed scalar build. `Trial` labels are present from trial 1 and flats are two-space prefixed; legacy MF `haz2_run` misses **stars**. The “one-line acceptance test” below both omits `MULTILINE` and fails to validate order, flags or fixed-horizon selection; check the full contract in [E-MF-007](<../../empirical-findings/E-MF-007-lkh-trace-contract-reaudit.md>). The per-consumer table is a historical lead list, not a new adjudication or blanket guarantee. Do not propagate R1/R6/anytime flags or declare their performance costs unaffected without route-specific replay.

Author: route-mf. Companion to **E-MF-002** (the instrument record: what LKH prints and the
`T == Trials.min` acceptance test). Purpose: name every consumer of LKH trace output, its
regex, whether it is affected by the defect found in M-F, and which published numbers are
thereby void.

## 0. The defect in one paragraph

LKH prints, per trial, **one** line with a trial ordinal and, in the first trial of the
first run, only un-ordinaled mid-run prints; non-improving trials are printed bare
(`Cost = … , Time = … sec. ` or `* Cost = …`) and improving trials with a leading `* `.
Consequently **a regex anchored on `^\s*\*?\s*(\d+):\s*Cost` matches only lines that carry
an ordinal**, which on real logs is a tiny subset of trials: at `TRACE_LEVEL=1` the ordinal
is printed **only on improving trials** (measured in R1's own logs: 17–51 ordinal lines
against 414–1385 trials), and at `TRACE_LEVEL=2` a large share of trials prints no
ordinal at all. Any consumer whose regex **requires** the `\d+:` index therefore counts
ordinal-carrying lines, i.e. roughly *improving* trials, not trials. The structural fix is
either (a) `TRACE_LEVEL ≥ 2` + a decoder validated by `T == Trials.min` (M-F's
`src/decode_lkh_trace.py`), or (b) never use the event count as a quantity — only the
final `Cost.min` / tour file (those are unaffected).

## 1. Verdicts per consumer

Legend: **DEFECT=yes** ⇒ the code or its output quantity is wrong for trials/events;
**DEFECT=no** ⇒ regex may be partial but the quantity used is unaffected.
"Affected published numbers" lists files/claims whose numbers must be treated as void
(not deleted).

| # | consumer | regex / mechanism | trial level | DEFECT | affected published numbers |
|---|---|---|---|---|---|
| 1 | `tsp/routes/r1_sched/run_lkh.py` (`RE_EVENT`) | `^\s*(?:\*\|Run)\s+(\d+):\s+Cost = (\d+)…` — **requires** the index | 1 (default `cell["trace"]` = 1) | **yes** | `results/phase1_preproc.csv`, `phase2_candset.csv`, `phase3_u5k_B60.csv` columns **`n_trials`** and **`first_trial_wall_s`/`min_trial_wall_s`**; every `anytime.csv` written by this script; derived claim **R1 notebook P3 table "improving trials" and "trials executed"** and P3 Observation 1 ("1385 trials tie 428 trials", "extra trials beyond ~400 do not buy cost") — the *trial* part of that sentence is void; the wall-cost numbers are NOT affected (they come from the harness timestamps / `Cost.min`). |
| 2 | `tsp/harness.py` `_LKH_EVENT` / `_parse_anytime_lkh` | same anchored regex | 1 | **yes (latent)** | `anytime.csv` of `tsp/harness.py` runs is a list of ordinal-carrying (≈ improving) events only. Current TSP tables use `cost_at_budget` from these events — at budgets ≥ a few seconds the last **improving** event before B is what is reported and equals the best cost by B, so the *reported costs* are right; but the event list is **not** a trial trace and must not be used for hazard/throughput. `research/audits/artifacts-v1/harness-5a4df5dd.py` (frozen v1 audit copy) has the same defect. |
| 3 | `tsp/routes/r6_dual/common.py` `EVENT_RE` / `parse_lkh_log` | `^\s*(\*|\s+)\s*(\d+):\s*Cost = …` — index required | 2 | **yes** | `events` (used by `control_roundtrip.py` `A_n_events/B_n_events/seq_same`, `exp_budget.py`), `rec["n_trial_lines"]`. R6's *cost* conclusions (`cost_at`, `pi`/candidate round-trip identity, α extraction) do **not** depend on events; the round-trip equality of event sequences is weaker than claimed (it compares only the ordinal-carrying subset). R6 record numbers that quote n_events must be re-labelled "improving-trial lines". |
| 4 | `tsp/routes/r6_dual/parse_probe2.py` | `len(re.findall(r": Cost = ", text))` (diagnostic print) | 2 | no (diagnostic) | none — but the printed "trial_lines" is a raw line count and should not be read as trials. |
| 5 | `tsp/routes/r6_dual/exp_budget.py`, `me_lkhalpha.py`, `control_roundtrip.py` | `TRACE_LEVEL` 1/2 but consume only `Cost.min`, files (`pi`, `cand`, tours) | 1–2 | no | none: final costs and dumps are reliable (verified: `Cost.min` and the tour file agree in all 16+16 M-F cells). |
| 6 | `tsp/routes/r6_dual/consolidate.py` | reads prior JSONs (no parsing) | – | no | inherits #3 only through `n_events` labels. |
| 7 | `tsp/analysis/struct/acquire*.py`, `counterexamples.py`, `mc_avsb.py`, `tsp/analysis/tsplib/lkh_generate.py`, `tsp/runs/blocklns/scripts/gen_lkh_inputs.py` | run with `TRACE_LEVEL=0`, use tour files/final cost | 0 | no | none. |
| 8 | M-F itself: `src/gen_traces.py` (**superseded**), `src/hazard_quick.py` | anchored `^\*\s+(\d+):` / `^\s{2,}(\d+):` | 2 | **yes** | `data/traces.csv` (all block 1–2 cells), `data/analysis_quick.json`, and the numbers in **E-MF-001 items 1–2**, **C-MF-001 (a),(b)**, block-2 HANDOFF "verified facts" 1–3. Explicitly void since E-MF-002. |
| 9 | M-F `src/decode_lkh_trace.py` (replacement) | ordinal-carrying lines **whose count is checked against `Trials.min`** | ≥1 | **no** (certified) | none; used for E-MF-003 (all cells). |

## 2. The one-line acceptance test (copy into any consumer)

```python
import re
n_decoded = len(re.findall(r"^\*?\s*\d+:\s*Cost = ", text))       # ordinal lines
n_trials  = int(re.search(r"Trials\.min = (\d+)", text).group(1))  # LKH's own count
ok = (n_decoded == n_trials)          # TRACE_LEVEL >= 2 required for this check
```
At `TRACE_LEVEL=1` the check is trivially false and **the consumer must not use trials**:
the only reliable quantities at level 1 are `Cost.min`, the run-line `Run k:  Cost = …`
and the `Trials.avg`/`Time.total` summary lines.

## 3. Measured evidence for the R1 case (the one with published tables)

Re-decoded R1's P3 u5k cells (`tsp/runs/r1sched/p3_*/u5k/60s/seed1/solver.log`, the
files `phase3_u5k_B60.csv` was built from):

| tag | `n_trials` in CSV / notebook | true trials (`Trials.avg`) | improving (decoded) | CSV value is |
|---|---:|---:|---:|---|
| p3_alpha_ip100 | 26 | 1385 | 25 | improving + 1 |
| p3_delau_ip100 | 18 | 818 | 17 | improving + 1 |
| p3_nn | 52 | 923 | 51 | improving + 1 |
| p3_delau_ip0 | 41 | 1000 | 40 | improving + 1 |
| p3_default | 20 | 414 | 19 | improving + 1 |

The "+1" is `Run k: Cost = …` matching the same regex. So the CSV's "n_trials" column is
**the number of improving trials** (regardless of `TRACE_LEVEL`, because the ordinal is
printed only on improving trials at level 1), and R1's table labelled "trials executed" is
wrong by 20–50×. R1's **cost** columns are unaffected (harness timestamps/`Cost.min`), so
R1's scheduling conclusions about wall-clock cost stand; only the trial-throughput and
"extra trials don't buy cost" argument needs restating with the true counts (e.g.
ALPHA IP=100 really executed 1385 trials with 25 improving; DELAUNAY mc8 428 with 18).

## 4. Required actions for other routes (owner: Lead to route)

1. R1: mark `n_trials` / `first_trial_wall_s` / `min_trial_wall_s` void in the three
   `results/*.csv`; restate P3 Observation 1 with true trial counts (no other number
   changes).
2. R6: relabel `events`/`n_events`/`n_trial_lines` as "improving-trial lines"; the
   round-trip claim becomes "the improving-trial sequences agree".
3. Everyone: use `tsp/routes/mf_info/src/decode_lkh_trace.py` or re-enable
   `TRACE_LEVEL ≥ 2` + the §2 test before quoting trial counts.
