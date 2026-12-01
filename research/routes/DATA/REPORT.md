# DATA route report — TSPLIB case library (task-7)

Status: **partial checkpoint** (2026-12-01 17:24 CST) due to session stop-and-handoff.
Task id: task-7. Write scope: `data/raw/tsplib/**`, `tsp/analysis/tsplib/**`,
`research/notes/tsplib-case-library.md`, `research/routes/DATA/**`.

## What is verified

- Instances: **111/111** downloaded and parsed by two independent
  parsers; 0 failures. Types {"EUC_2D": 78, "GEO": 10, "ATT": 2, "EXPLICIT": 17, "CEIL_2D": 4}; sizes
  {"small_exact": 58, "medium": 40, "large": 11, "xl": 2}. All 111 have a published optimal value from
  Reinelt's TSPLIB95 STSP table (Wayback snapshot) corroborated by mastqe
  `solutions`; every instance parses with the Lead-extended `tsp/harness.py`.
- Tours: **19** files, **19 verified** (permutation + two
  independent length recomputations + header-length agreement), **18**
  with recomputed length == published optimum, **0** generated reference
  tours not proven optimal. `d18512` reference tour is the published Waterloo
  tour (645244, 6 above optimum 645238) and is labelled non-optimal.
- Published optimal tours recovered from primary sources: `pla85900` only
  (Waterloo/Concorde official optimal tour). `d18512` published tour is good,
  not optimal. Wayback has no archived `.opt.tour` files from Heidelberg.

## Counts by size class

| size_class | n | EUC_2D | CEIL_2D | ATT | GEO | EXPLICIT | has tour | tour==published optimum |
|---|---|---|---|---|---|---|---|
| small_exact | 58 | 36 | 0 | 1 | 7 | 14 | 13 | 13 |
| medium | 40 | 32 | 1 | 1 | 3 | 3 | 4 | 4 |
| large | 11 | 10 | 1 | 0 | 0 | 0 | 1 | 0 |
| xl | 2 | 0 | 2 | 0 | 0 | 0 | 1 | 1 |
| **total** | 111 | 78 | 4 | 2 | 10 | 17 | 19 | 18 |

## Failed / dead sources

Heidelberg TSPLIB95 host (timeouts), iwr.uni-heidelberg.de ("not available"),
elib.zib.de (502), tsp.gatech.edu (502); Wayback `.opt.tour` snapshots absent.
No GitHub API code search available unauthenticated; therefore no systematic
`.opt.tour` mirror search was completed.

## Gaps

92/111 reference tours missing (generation interrupted): `brd14051, d15112, d1655, d198, d2103, d493, d657, dantzig42, dsj1000, eil101, eil76, fl1400, fl1577, fl3795, fl417, fnl4461, fri26, gil262, gr120, gr137, gr17, gr202, gr21, gr229, gr24, gr431, gr48, gr666, hk48, kroA100, kroA150, kroA200, kroB100, kroB150, kroB200, kroC100, kroD100, kroE100, lin105, lin318, linhp318, nrw1379, p654, pcb1173, pcb3038, pcb442, pla33810, pla7397, pr1002, pr107, pr124, pr136, pr144, pr152, pr226, pr2392, pr264, pr299, pr439, pr76, rat195, rat575, rat783, rat99, rd100, rd400, rl11849, rl1304, rl1323, rl1889, rl5915, rl5934, si1032, si175, si535, st70, swiss42, ts225, tsp225, u1060, u1432, u159, u1817, u2152, u2319, u574, u724, ulysses16, ulysses22, usa13509, vm1084, vm1748`

Resume (resume-safe, ledger-driven):

```bash
.venv/bin/python tsp/analysis/tsplib/lkh_generate.py --max-total 2400
.venv/bin/python tsp/analysis/tsplib/build_index.py
```

## Artefacts

`data/raw/tsplib/{INDEX.json, README.md, published_optima.json,
generation_ledger.json, instances/, tours/, sources/}`,
`tsp/analysis/tsplib/{tsplib_lib.py, build_index.py, lkh_generate.py}`.
