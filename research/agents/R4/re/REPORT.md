# Round 4 — Route RE (Reverse Engineering of high-quality reference solutions)

Opened: 2026-12-02. Agent: RE. Code: `tsp/routes/r4_re/`. Artifacts: `tsp/routes/r4_re/data/`.

## Question

What structure do optimal and near-optimal tours have that a local search can
recognise and use?

- (a) **Ladder / segment stability**: are optimal tours composed of
  segment-optimal (Held-Karp over k consecutive vertices) sub-segments at a rate
  that near-optimals are not?
- (b) **Symmetric-difference decomposition**: does `OPT Δ LKH-local-opt` have a
  characteristic decomposition (number of alternating cycles, scaling in n,
  dependence on gap)?
- (c) **Repair path**: what is the smallest set of moves converting an LKH local
  optimum into the optimum, and how predictable are those moves from the local
  state alone?

## Constraints (binding)

- Reference tours are OFFLINE RESEARCH INSTRUMENTS ONLY. No evaluated solver may
  read a reference tour or the reference optimal value (`research/algorithm_eval_protocol.md`,
  charter §5.1).
- No comparative benchmarks run in this lab; only a pre-registered manifest for the Lead.

## Plan

1. Instruments: exact segment-optimality via Held-Karp over k-windows (k<=14–16)
   on dev instances; fraction of segment-optimal k-windows vs k and vs gap.
2. Ladder/stripe structure + spatial clustering of differing regions.
3. Symmetric-difference alternating-cycle decomposition (TOOL offline instruments).
4. At most one mechanism + pre-registered manifest.
5. MATH: a precise segment-stability statement, PROVEN or FALSIFIED.

## Pre-registered experiments

(filled in below as they are registered)


## Status log

### 2026-12-02 17:55 — instruments built, first calibration fact

- `tsp/routes/r4_re/kwin.py`: exact Held-Karp over k-windows, two predicates
  (fixed-outside = R2 window; free-boundary = min Hamiltonian path on the window
  must equal the window's own path). Validated against brute force
  (40 random windows, k=4..8: DP, free-boundary and 2-opt-scan all exact, 0 bad).
- `tsp/routes/r4_re/gen_tours.py`: LKH-3.0.6 tours at several TIME_LIMITs/seeds on dev
  instances (`data/tours/<inst>/<budget>s_seed<s>/`), binary digest recorded.
- `tsp/routes/r4_re/ensemble.py`: pairwise tour differences, per-cycle gains, backbone.

**Calibration (EMPIRICAL, first-pass):** pr1002 reaches the published optimum 259045 at
TIME_LIMIT=2 s on both seeds (and at 5,10,20,60 s) — LKH's first local optimum *is* the
optimum on this instance. Hence pr1002 **cannot** answer (b)/(c) (no residual gap).
Gap ladder must come from d1291, nrw1379, fl1400, d1655, pr2392 and from artificially
handicapped LKH runs.

### 2026-12-02 18:10 — instrument v2 (C DP) and the Q1 calibration correction

- `kwin.py` numpy DP: 93 ms/window at k=12 (free-boundary 13 s/window: it DTMs
  over all end pairs). Replaced for production by `kwindow_dp.c`
  (`cc -O3 -march=native`), driver `query_dp.py`: **1.4 s for ALL n=1291 windows at k=11**
  (~1 ms/window). Cross-checked window-for-window against the numpy DP
  (/tmp/test3.py, 5 random windows x 3 predicates, 0 mismatches) and the first 6
  windows against brute force.
- `exp_q1.py`: Q1 = for every (instance, tour, k) over ALL n windows, count
  fo_bad (fixed-outside improvable = the R2 predicate), fb_bad (free-boundary =
  R2's complement; a violation CERTIFIES that the tour is not segment-local),
  t2_bad (in-window improving 2-opt).

**First Q1 numbers (d1291, k=11, 1 s seed 1 tour, cost 51195 = 7754 ppm above
optimum):** fo_bad = 0, t2_bad = 981, fb_bad = 204. So LKH-3's *non-optimal*
tour is fixed-outside segment optimal for every k<=11 window (R2's finding
reproduced at 204/1291 = 15.8 % free-boundary-violating windows) — the R2
predicate is nearly vacuous on LKH tours, while the free-boundary predicate is
NOT. This is the core dichotomy Q1 must quantify across k and gap.
