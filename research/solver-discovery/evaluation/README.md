# Round-4 evaluation layer (EV lab territory)

Everything a comparative claim must pass through. Frozen by the Lead at dispatch
and owned afterwards by the EV lab.

## 1. Suites

`suites.json` — dev (tune), val (confirm once), test (closed). Partition is by
**instance**; never by edge, trace or seed. Generated instances are produced from
TSPLIB-style coordinates with recorded seeds (EV generates and checksums them
into `tsp/instances/generated/`, which is git-ignored; the seed ledger is not).

Primary budgets: n ≤ 600 → 1, 5 s; 600 < n ≤ 2500 → 2, 10 s; n > 2500 → 5, 30 s.
Short budgets are deliberate: preprocessing is 95–97 % of a short run, and
"time to equal quality" is an explicit Round-4 objective.

## 2. Baselines

1. `vendor/lkh3-official/LKH` — repository reference configuration, default
   parameters (`RUNS=1 SEED=s TIME_LIMIT=T TRACE_LEVEL=1`). Binary digest is
   recorded in every run dir.
2. A dev-tuned LKH config (EV selects on dev, confirms on val) — separates
   tuning gains from mechanism gains. **Not available yet**; until it is, a
   candidate must beat baseline 1 under its *own* default configuration.
3. GA-EAX (n ≤ 10k) where it applies.

## 3. Verifier

`tsp/harness.py` `parse_tsplib` + `check_tour` recompute every reported tour with
an independent distance implementation (EUC_2D nint, CEIL_2D ceil, ATT ψ
pseudo-Euclidean, GEO with TSPLIB's truncated π, EXPLICIT matrices). Any tour that
fails is excluded from claims. EV must also verify that the 22 reference tours in
`data/raw/tsplib/tours/` reproduce the published optima and report the 92 missing.

## 4. Measurement queue

Heavy measurements (> 60 s of wall time in aggregate, or timing-sensitive
comparisons) are submitted to the Lead, who schedules them serially and
interleaved on the idle host:

```
request  → Lead checks the submission manifest (code revision, binary digests,
           parameters, seeds, pre-registered prediction)
         → Lead runs A,B,A,B interleaved, EV verifies tours and files the table
         → result path returned to the requesting route
```

Requests are filed in `research/solver-discovery/evaluation/queue/` as
`Q4-<NNN>-<route>.md` (Lead mints the number). Agents keep informal exploration
runs inside their own route data dirs; those are *not* usable as evidence for a
comparison claim until re-run under the queue.

## 5. Reporting contract

Every comparative table states: budget kind (wall), grace, load, seeds,
`cost_at_budget` vs `final_cost`, DNF counts, paired mean relative difference
with bootstrap CI and sign test, and the per-cell wins/losses. Feature/model
costs inside the loop are counted against the budget.

## 6. This round's bar

- "Interesting": ≥ 100 ppm mean gap improvement at equal budget (or ≥ 5 %
  time-to-equal-quality) over baseline 1, replicated on val.
- "Promising": ≥ 500 ppm, or win on the majority of instance-budget cells.
- Anything below is noise, as is any comparison not interleaved.

---

## 7. What EV measured (appended 2026-12-02 by the EV lab; Lead text above unchanged)

### 7.1 Instruments (code + data)

* `tsp/routes/r4_ev/verify.py` — independent verifier (own TSPLIB parser and
  distances; does not import `tsp/harness.py`). Selftest: 22/22 reference tours
  feasible and length-recomputable, 21 exactly equal to the published optimum,
  `d18512` +6 (documented: that tour is not optimal); 4/4 deliberate
  corruptions detected (duplicate node, missing node, out-of-range node,
  permutation-valid but cost-inflated). Against the harness's distances: 0
  mismatches on 31 820 random node pairs over all 111 instances.
  → `research/agents/R4/ev/data/verify_selftest.json`.
* `tsp/routes/r4_ev/bench.py` — the protocol driver: `gate` (solver readiness:
  digest, smoke run, at least one timed search event), `run` (serial, pinned,
  rotated interleaving), `report` (rebuild every table from artefacts).
* `tsp/routes/r4_ev/audit_reference.py` — 111 instances parsed, 0 errors; 22
  tours checked; **89** instances without a reference tour (the earlier "92" was
  an arithmetic slip, 111 − 22 = 89); the 8 generated instances written to
  `tsp/instances/generated/` with seed + sha256 in
  `research/agents/R4/ev/data/generated_ledger.json`.

### 7.2 Protocol additions EV made binding

1. **Tour-time evidence (v2.1).** A run establishes cost `c` at budget `B` only
   if the tour holding `c` existed at `t* <= B` (last `Writing OUTPUT_TOUR_FILE`
   event, or a completed run whose tour that file is), an event reaching exactly
   `c` happened at `<= B`, and `c` re-verifies. Everything else is `no-evidence`
   or `DNF`. Reason: LKH rewrites the tour file for every run and every
   improving trial, so a kill at `B + grace` can upgrade a cell price after the
   deadline, and a later cell of the same instance can overwrite it.
2. **Status stratification.** DNF is reported as `DNF_preprocessing` /
   `DNF_killed` / `DNF_no_event`; cells show `mean [min..max] (k/N)` plus the
   count of runs without evidence.
3. **Baseline family.** `lkh_ref` (ALPHA), `lkh_quadrant`, `lkh_delaunay`,
   `lkh_nn`; a candidate that changes candidate construction/ordering must beat
   the **best** of them on the same cell.

### 7.3 Dev baseline record (the number other routes must beat)

Wall budget `TIME_LIMIT = B`; 2 seeds (1, 2); reference binary
`vendor/lkh3-official/LKH` sha256 `a9a2d03c…`; pinned `taskset -c 20`, arm
rotation, load 2–7. Cell price = median of tour-evidenced runs; ppm = relative
change vs `lkh_ref` on that cell. Full artefacts:
`research/agents/R4/ev/data/baseline_dev/` (status: **re-run needed for
byte-reproducibility** — the instrumented binary was rebuilt after the run, see
`data/baseline_dev/RERUN_NEEDED.md`) (`table.md`, `summary.json`,
`table.json`, `runs.jsonl`, per-run `meta.json`).

| cell | ref cost | ref ppm | quad Δppm | delaunay Δppm | nn Δppm | runs without evidence (ref/quad/del/nn) |
|---|---|---|---|---|---|---|
| d1291@2 s | 50932 | 2569 | -2523 | -1178 | +111571 | 0/1/0/1 |
| d1291@10 s | 50868 | 1329 | -904 | -875 | +55673 | 0/0/0/0 |
| d1655@2 s | — |  | — | — | — | 2/1/0/1 |
| d1655@10 s | 62128 | 0 | +0 | +32 | +2286 | 0/0/0/0 |
| fl1400@2 s | 20396 | 13365 | -13140 | -8629 | +61311 | 0/0/0/0 |
| fl1400@10 s | 20166 | 1938 | -1934 | -74 | +19910 | 0/0/0/0 |
| nrw1379@2 s | 56646 | 141 | +150 | -53 | +0 | 0/0/0/0 |
| nrw1379@10 s | 56640 | 44 | +18 | +0 | -26 | 1/0/2/0 (stage artefact) |
| pr1002@2 s | 259045 | 0 | +0 | +0 | +4206 | 0/0/2/0 |
| pr1002@10 s | 259045 | 0 | +0 | +0 | +1673 | 2/2/2/2 (stage artefact) |
| pr2392@2 s | — |  | — | — | — | 2/0/2/0 |
| pr2392@10 s | 378043 | 29 | +402 | -29 | +594 | 0/0/0/0 |
| c_r4_dev1@2 s | — |  | — | — | — | 2/0/0/1 |
| c_r4_dev1@10 s | 1644598 | — | -62 | +10 | +6472 | 0/0/0/0 |
| g_r4_dev1@2 s | — |  | — | — | — | 2/0/0/0 |
| g_r4_dev1@10 s | 3695602 | — | +63 | +0 | +17 | 0/0/0/0 |
| u_r4_dev1@2 s | — |  | — | — | — | 2/0/1/0 |
| u_r4_dev1@10 s | 3057428 | — | +0 | +274 | +1090 | 0/0/0/0 |

Cell order is alphabetical; `—` = no tour-evidenced value at that budget; the last
column counts seed runs with no evidence at all (DNF or killed before a tour
existed), so `0/0/0/0` means every run in that cell is tour-evidenced.
The two `(stage artefact)` rows are 10 s cells that ran after 2 s cells of the
same instance in one sweep and were hit by LKH's 33 s between-runs deadline
(`LKHmain.c:73`, FINDING F-2 in the EV report) — they are excluded from
conclusions.

**Reading.** (i) On the short budget of the 600 < n ≤ 2500 regime the reference
configuration is preprocessing-bound: 4 of 8 instances have no value at 2 s and
`fl1400@2 s` is 1.34 % off. (ii) `CANDIDATE_SET_TYPE = QUADRANT` (one
parameter, no new mechanism) recovers 0.19–1.31 % on the clustered/circle
instances and Θ(preprocessing) time-to-first-tour (1.54 s → 0.13 s median);
it is the strongest baseline on 5 of the 13 evaluable cells. (iii) `nearest
neighbour` is decisively worse (0.6–11 %) and is kept only as the "cheap
no-ascent" control. (iv) At 10 s most dev cells are within noise of each other
except the clustered/circle pair.

### 7.4 Open gates before anything is "good"

* 2 seeds only (3-seed launcher ready: `data/specs/*_ctl.json`); needs an idle
  window from the Lead.
* val/test grids not measured.
* the harness `cost_at`/`_parse_anytime_lkh` semantics remain "any event ≤ B";
  EV's table is stricter and supersedes it for any published claim.
