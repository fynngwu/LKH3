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
