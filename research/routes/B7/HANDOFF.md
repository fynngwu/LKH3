# B7 handoff — state for the next agent

Date: 2026-12-04. Route owner: b7-robotics. Nothing is committed (Lead commits at the block boundary).

## State

- 16 K6 profiles, 3 H6 hypotheses, 1 domain report, 1 probe. Index rows appended to
  `research/knowledge/INDEX.md` and `research/hypotheses/INDEX.md`.
- The single permitted probe is spent: `tsp/routes/r6_b7/probe_kick_locality.py` (14 s, 2 instances,
  16 seeds) plus the protocol-mandated neutral-start control (`--start nn`, 12.5 s).
  `data/probe_kick_locality.tsv` is **ORACLE-CEILING only, not a kick-quality measurement**;
  `data/probe_kick_locality_nn.tsv` is the neutral-start number. Do not re-run expecting new info.

## What is ready to be picked up (in priority order)

1. **H6-B7-001** (persist don't-look state). Needs: a counter of node examinations inside
   `LinKernighan()` and a switch that does not clear `Node->Next` for untouched nodes at trial start
   (`FindTour.c` currently zeroes `OldPred/OldSuc/NextBestSuc/BestSuc` and `LinKernighan.c`
   re-activates through the `InBestTour` mask). Read `research/notes/lead-round6.md` first — the
   inherited "reactivates all nodes" premise is wrong.
2. **H6-B7-003** (kick-anchored exact windows). Harness: `probe_kick_locality.py` already produces
   kicks + a 2-opt baseline per seed; add a `≤12`-node exact window at the 4 cut points
   (`tsp/mathtools/exact.py` exists) and compare `c_after`.
3. **H6-B7-002** (LB-anchored budget rule). Cheapest first step is offline: replay existing
   `tsp/runs/` traces with `(cost_t − LB)/LB` and look for a threshold that reproduces 3×-budget
   quality at 60 % budget. Needs a `LowerBound` parser — `tsp/harness.py:525` does not have one.

## Open questions

- Does the 0.42–1.0 n dirty region shrink on larger n? The probe suggests *yes* (fnl4461 0.42 n vs
  pr1002 1.0 n) but with two instances this is a hypothesis, not a finding. A `u5k`/`pcb3038` run of
  the same script (≈ 15 s each) is cheap and would sharpen H6-B7-001's regime.
- ~~Is the `d1291.tour` file inconsistent?~~ **Resolved and retracted** (Lead, AUD-V-6-001): run
  `scripts/verify_reference_tours.py`.  All 22 tours check out; only `d18512` is +6, as already
  disclosed.  The probe's oracle-start numbers are an upper bound (REPORT.md "Protocol note"); quote
  `data/probe_kick_locality_nn.tsv` for kick quality.
- RRTX (Ball & Gill) is the *right* incremental-search analogue for an anytime-reactive world
  (asymptotically optimal under graph changes). Not fetched, not profiled — a block-2 candidate.

## Files

- `research/domains/B7-robotics-path-planning.md`
- `research/knowledge/K6-B7-001-incremental-search-across-kicks.md` … `K6-B7-016-d-stentz-original-incremental-replanning.md`
- `research/hypotheses/H6-B7-001-persist-dontlook-state.md`, `H6-B7-002-lb-anchored-budget-rule.md`,
  `H6-B7-003-kick-anchored-exact-windows.md`
- `tsp/routes/r6_b7/probe_kick_locality.py`, `tsp/routes/r6_b7/data/probe_kick_locality.tsv`
  (regenerate: `OMP_NUM_THREADS=1 .venv/bin/python tsp/routes/r6_b7/probe_kick_locality.py --insts pr1002,fnl4461 --seeds 8 --kmax 30 --seg 300`)
- `research/routes/B7/REPORT.md`, `research/routes/B7/HANDOFF.md`
