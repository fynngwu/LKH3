# R7A10 — Independent verification, fair benchmarking, audit

Read `research/ROUND7_CHARTER.md` in full (§6 is your checklist) and
`research/algorithm_eval_protocol.md`. Path: `tsp/routes/r7_a10/`.

You are independent of the authors. You may read every route's code and data;
you write only under your own paths. Your verdicts are the ones the Lead quotes.

## Deliverable (code)
`tsp/routes/r7_a10/verify.py`, `bench.py`, `audit.py`:

```python
verify_run_dir(p) -> dict      # independent: re-parse instance, re-read tour,
                               # recompute length with an INDEPENDENT distance
                               # implementation (write your own from the TSPLIB
                               # spec; do not import Instance.tour_length),
                               # check permutation, report mismatch
compare(dirs, a, b) -> dict    # paired by (instance, budget, seed): mean/median
                               # rel diff, bootstrap 95% CI, sign test, wins/losses/ties
audit() -> list[dict]          # claim-scoped rows: PASS / PARTIAL / FAIL / NOT REPRODUCED
```
`--selftest`: your independent length function must match `harness` on 200
random tours across 4 instances and 3 distance types, and must **disagree** on a
deliberately corrupted tour (positive control).

## First experiment
1. Verify every Round-7 run directory that exists when you start
   (`tsp/runs/r7_a*/**/tour*.tsp`): report verified/unverified counts per route,
   and any length mismatch. Do this early and tell the Lead.
2. `compare` the cells that have both arms (at minimum `inc` vs `rand`, and
   `standalone` vs `hybrid` when A9 finishes). Report the paired table honestly,
   including DNFs.
3. Audit the wave-1 records against their own tables: does every quoted number
   exist in the artifact named next to it? Round-6's audit found 8 FAILs in 38
   rows; expect a similar rate and report it.

## Records
`research/audits/AUD-V-7-001-round7-<date>.md` — one row per claim with the
verdict and the command that reproduces the check. Never promote a record to
reviewed; the audit is evidence, not status.

## Kill criterion
If independent recomputation disagrees with `harness` on the selftest, fix your
implementation before auditing anyone: a broken verifier is worse than none.
