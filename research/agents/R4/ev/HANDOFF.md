# R4-EV — HANDOFF (Round 4, evaluation & adversarial review)

Written 2026-12-02 18:55 Asia/Shanghai by the EV lab. Status: block complete,
**open gate: 3-seed re-run of the dev grid in an idle window**.

## 1. Current question

What is the measurement layer every Round-4 solver claim is held to, and what
exactly must a candidate beat? (Answer below: it must beat the *best* member of
a parameter-only baseline family, under tour-evidence semantics.)

## 2. Confirmed facts

| fact | grade | artefact |
|---|---|---|
| 111/111 TSPLIB instances parse (EUC_2D 78, GEO 10, EXPLICIT 17, CEIL_2D 4, ATT 2); every one has a published optimum | PROVEN | `data/reference_audit.json` |
| 22/22 reference tours are feasible; 21 equal the published optimum; `d18512` is +6 (documented as non-optimal) | PROVEN (verifier) | `data/verify_selftest.json` |
| **89** instances have no reference tour (not 92) | PROVEN | `data/reference_audit.json` |
| The EV verifier and `tsp/harness.py` agree on distances for all 5 formats (31 820 random pairs, 0 mismatches) | EMPIRICAL | log in REPORT.md §3 |
| 8 generated instances regenerate bit-identically from their seeds | PROVEN | `data/generated_ledger.json` |
| LKH rewrites the output tour after every run and every improving trial; the external wall kill can therefore upgrade a cell price **after** its deadline, and a later cell can overwrite an earlier cell's tour | PROVEN (source + trace) | `LKHmain.c:131`, `FindTour.c:93`, `SolveSubproblem.c:245,266`; REPORT.md F-2 |
| Under tour-evidence semantics, the reference configuration has **no value at 2 s on 4 of 8 dev instances** (preprocessing-bound) and is 1.34 % off on fl1400@2 s | EMPIRICAL | `data/baseline_dev/table.md` |
| `CANDIDATE_SET_TYPE=QUADRANT` is 0.19–1.31 % better than ALPHA on the clustered/circle dev instances and never worse; NN is 0.6–11 % worse | EMPIRICAL (2 seeds, wall budget, load 2–7; Lead's dev probe REPLICATED in direction and magnitude) | `data/baseline_dev/table.md`, `table.json` |
| `vendor/builds/r4-src/LKH` was rebuilt 3× in 25 min (cb9f62d1→7e01bde4→a80e755d) | PROVEN | REPORT.md F-1 |

## 3. Completed derivations / constructions

* Independent verifier (`verify.py`): own parser, `nint`/`ceil`/ATT/GEO
  (π = 3.141592, RRR = 6378.388) / EXPLICIT matrix formats; selftest against
  the 22 references plus 4 constructed corruptions.
* Measurement driver (`bench.py`): gate / run / report. Pinned serial runs,
  arm rotation, per-run `meta.json` with binary digest (start **and** end),
  params, load, instance hash; DNF stratified; JSONL + markdown + JSON.
* Protocol v2.1 rule (see §4 of the eval README §7.2).

## 4. Tried algorithms / instruments

* Reference LKH (ALPHA), LKH QUADRANT, LKH DELAUNAY, LKH NEAREST-NEIGHBOR, all
  `RUNS=1 TRACE_LEVEL=1 TIME_LIMIT=B`, same binary.
* EAX evaluator import (`data/eax_reanalysis/`): the Round-1 campaign
  (CPU-cutoff semantics) re-filed and re-verified; **not** comparable cell for
  cell, kept for the record.

## 5. Falsified conjectures / wrong numbers (with their cause)

* "harness anytime = any event ≤ B is good enough" → FALSIFIED by the
  pr1002@10 s and d1291@2 s cells (F-2).
* My own first 18:45 dev table (stale `trials.csv`) → superseded, see REPORT
  §3 v2.1.
* `data/baseline_dev_nocpu/` (bare TIME_LIMIT) → control only; its rows are
  `no-evidence` under v2.1.

## 6. Open difficulties

1. **Seeds**: 2 on the final table (host load 3–7, other agents). 3-seed
   launcher ready: `data/specs/lkh_{ref,quadrant,delaunay,nn}_ctl.json`, ~21 min
   at low load. Needs a Lead-scheduled idle window.
2. **Stage artefact** in 10 s cells that follow 2 s cells of the same instance
   (33 s between-runs deadline): fix by ordering budget-major, or by running
   each instance's 10 s cells in a separate sweep.
3. `time_to_first_tour` requires the instrumented build (trial file) — the
   instrumented binary must be **frozen** (fixed digest) for a whole grid.
4. val / test grids not measured; the test split stays closed until freeze.

## 7. Next questions

* Does the QUADRANT advantage survive at 3 seeds and at ≥ 20 s (i.e. is it a
  preprocessing-cliff effect only)?
* Can a *mechanism* (cheap candidates or partial α) reproduce 1.3 % at fl1400@2 s
  while staying within noise of QUADRANT at 10 s? That, and not "beat ALPHA", is
  the Round-4 bar (≥ 100 ppm vs the **best** baseline on ≥ 5 cells).
* Adopt tour-evidence wording in `evaluation/README.md` §4 and
  `algorithm_eval_protocol.md` §B (Lead decision).

## 8. Repro commands

```bash
# verifier selftest (0.2 s)
.venv/bin/python tsp/routes/r4_ev/verify.py selftest
# reference-data audit (1 s)
.venv/bin/python tsp/routes/r4_ev/audit_reference.py
# rebuild every table from artefacts (no runs)
.venv/bin/python tsp/routes/r4_ev/bench.py report --in-dir research/agents/R4/ev/data/baseline_dev
# dev grid, 4 arms, 2 seeds, ~14 min at load ~3 (NEVER run in parallel)
.venv/bin/python tsp/routes/r4_ev/bench.py run --split dev --budgets 2,10 --seeds 1,2 --core 20 \
  --solver ref=research/agents/R4/ev/data/specs/lkh_ref.json \
  --solver ref_quad=research/agents/R4/ev/data/specs/lkh_quadrant.json \
  --solver ref_delaunay=research/agents/R4/ev/data/specs/lkh_delaunay.json \
  --solver ref_nn=research/agents/R4/ev/data/specs/lkh_nn.json \
  --out research/agents/R4/ev/data/baseline_dev --time-limit-s 1500
# gate any candidate before it is scheduled
.venv/bin/python tsp/routes/r4_ev/bench.py gate --solver cand=<spec.json> --core 20
```

## 9. Confidence

High on the reference-data and verifier facts (PROVEN), high on the protocol
findings (source-anchored), **medium** on the size of the QUADRANT deltas (2
seeds, wall clock, shared host, 4-arm rotation rather than pairwise
interleaving). The vetoes in REPORT.md §4 stand independently of the deltas'
sizes.
