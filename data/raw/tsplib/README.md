# TSPLIB95 symmetric-TSP case library (validated)

Curated research dataset: every symmetric TSPLIB95 instance obtainable, with
reference tours and independently recomputed lengths. Built by the
data-curation lab (task-7). **Status: checkpoint 2026-12-01 17:24 CST — partially complete,
see Gaps.**

## Provenance (all sources verified reachable on 2026-12-01 UTC)

| artefact | source | notes |
|---|---|---|
| 111 `.tsp` instances | https://github.com/mastqe/tsplib (branch `master`, raw `https://raw.githubusercontent.com/mastqe/tsplib/master/<name>.tsp`) | mirror of Heidelberg TSPLIB95 symmetric TSP data; 111/111 downloaded, per-file HTTP status+sha256 in `sources/mastqe_download_log.json` |
| published optimal values (111/111) | Reinelt TSPLIB95 "Symmetric TSPs / Optimal solutions" table via Wayback: `https://web.archive.org/web/20120121114754id_/http://comopt.ifi.uni-heidelberg.de/software/TSPLIB95/STSP.html` (snapshot 20120121114754) | saved as `sources/STSP_wayback_20120121114754.html`; corroborated by `https://raw.githubusercontent.com/mastqe/tsplib/master/solutions` (`sources/mastqe_tsplib_solutions.txt`); JSON with per-value provenance in `published_optima.json` |
| `pla85900` optimal tour | `https://www.math.uwaterloo.ca/tsp/pla85900/data/pla85900_opt.tour` | official Concorde optimal tour, length 142382641; harness-recomputed 142382641 |
| `d18512` published tour | `https://www.math.uwaterloo.ca/tsp/d18512/d18512.tour` | published tour, length 645244 = 6 above optimum 645238 (NOT optimal); kept as high-quality reference |
| remaining tours | LKH-3.0.6 (`vendor/lkh3-official/LKH`) generated | exact seed/budget/command in `generation_ledger.json`; pinned `taskset -c 23 nice -n 10`, one process at a time |

**Dead sources (do not retry):** `comopt.ifi.uni-heidelberg.de` (timeouts),
`www.iwr.uni-heidelberg.de` ("not available"), `elib.zib.de` (502),
`tsp.gatech.edu` (502). Wayback has **no** archived `.opt.tour` files under
`.../software/TSPLIB95/tsp/` (availability API returned no snapshots), so
published per-instance optimal tours could not be recovered from Heidelberg
mirrors; only the Waterloo `pla85900`/`d18512` tours were obtainable.

## Verification method

Every tour is read with `tsp/harness.read_tour`, checked as a permutation of
`1..n`, and its length recomputed **independently twice**: with the Lead-extended
`tsp/harness.py` (EUC_2D/CEIL_2D/ATT/GEO/EXPLICIT) and with
`tsp/analysis/tsplib/tsplib_lib.py` (own implementation, TSPLIB95 distance
semantics; GEO uses truncated PI=3.141592 and latitude=first-coordinate
convention matching LKH `SRC/Distance.c`). `verified=true` requires both to
agree and, when the tour file carries a `COMMENT : Length = ...` header, to match
it. GEO and EXPLICIT were cross-validated by LKH-3 reaching the published
optimum (e.g. gr96=55209, si175=21407, pa561=2763).

## Coverage (this checkpoint)

- instances: **111/111** parsed; 0 errors. by type:
  {"EUC_2D": 78, "GEO": 10, "ATT": 2, "EXPLICIT": 17, "CEIL_2D": 4}; by size: {"small_exact": 58, "medium": 40, "large": 11, "xl": 2}.
- reference tours: **19** (19 verified), of which **18**
  have recomputed length equal to the published optimum; generated-reference
  (non-proven) count: **0**.
- published optimal values: **111/111** (the value table is complete even where
  a reference tour is still missing).

| size_class | n | EUC_2D | CEIL_2D | ATT | GEO | EXPLICIT | has tour | tour==published optimum |
|---|---|---|---|---|---|---|---|
| small_exact | 58 | 36 | 0 | 1 | 7 | 14 | 13 | 13 |
| medium | 40 | 32 | 1 | 1 | 3 | 3 | 4 | 4 |
| large | 11 | 10 | 1 | 0 | 0 | 0 | 1 | 0 |
| xl | 2 | 0 | 2 | 0 | 0 | 0 | 1 | 1 |
| **total** | 111 | 78 | 4 | 2 | 10 | 17 | 19 | 18 |

## Gaps (checkpoint)

19 of 111 tours are present; **92 instance tours are
missing** (everything not listed below, plus these names):
`brd14051, d15112, d1655, d198, d2103, d493, d657, dantzig42, dsj1000, eil101, eil76, fl1400, fl1577, fl3795, fl417, fnl4461, fri26, gil262, gr120, gr137, gr17, gr202, gr21, gr229, gr24, gr431, gr48, gr666, hk48, kroA100, kroA150, kroA200, kroB100, kroB150, kroB200, kroC100, kroD100, kroE100, lin105, lin318, linhp318, nrw1379, p654, pcb1173, pcb3038, pcb442, pla33810, pla7397, pr1002, pr107, pr124, pr136, pr144, pr152, pr226, pr2392, pr264, pr299, pr439, pr76, rat195, rat575, rat783, rat99, rd100, rd400, rl11849, rl1304, rl1323, rl1889, rl5915, rl5934, si1032, si175, si535, st70, swiss42, ts225, tsp225, u1060, u1432, u159, u1817, u2152, u2319, u574, u724, ulysses16, ulysses22, usa13509, vm1084, vm1748`

The generation pipeline is resume-safe and was interrupted by a session
handoff. Resume with:

```bash
.venv/bin/python tsp/analysis/tsplib/lkh_generate.py --max-total 2400
.venv/bin/python tsp/analysis/tsplib/build_index.py    # rebuild INDEX.json
```

Pass A/B/C policy: A = seed 1, default MAX_TRIALS(=n), TIME_LIMIT scaled by n
(4 s n<=300 … 60 s n>20000), `OPTIMUM=<published>` as early stopping only;
B = seed 2, `MAX_TRIALS=1e6`, larger TIME_LIMIT; C = seed 3 for n<=3000 misses.
For instances reached only by A, tours are final; killed mid-run instances are
simply absent (nothing half-written: tours are copied only after verification,
ledger is rewritten atomically).

## Loading in research code

```python
import tsp.harness as h
inst = h.parse_tsplib("data/raw/tsplib/instances/kroA100.tsp")   # full TSPLIB types
tour = h.read_tour("data/raw/tsplib/tours/kroA100.tour")
ok, length, note = h.check_tour(inst, tour)                     # permutation + length
# published optimum and provenance:
import json; e = {x["name"]: x for x in json.load(open("data/raw/tsplib/INDEX.json"))["instances"]}["kroA100"]
e["optimum"], e["optimum_source"], e["tour_source"], e["verified"]
```

## Layout

```
data/raw/tsplib/
├── INDEX.json              # machine-readable catalogue (this is the entry point)
├── README.md               # this file
├── published_optima.json   # optimum table + source URLs
├── generation_ledger.json  # every LKH-3 attempt: params, seeds, budgets, lengths
├── instances/<name>.tsp    # 111 raw TSPLIB files (never modified after download)
├── tours/<name>.tour       # verified reference tours (published or LKH-3)
└── sources/                # archived evidence: STSP table snapshot, download log,
                            # mastqe tree/solutions, published tour files
```

## Licence / attribution

TSPLIB data are widely redistributed for academic research; cite G. Reinelt,
*TSPLIB — A Traveling Salesman Problem Library*, ORSA Journal on Computing 3(4),
376–384 (1991). Instances here were obtained from the `mastqe/tsplib` GitHub
mirror of the Heidelberg TSPLIB95 collection (original host now dead); optimal
values from the archived TSPLIB95 STSP page; two published tours from the
University of Waterloo TSP pages. LKH-3 reference tours were computed with
Keld Helsgaun's LKH-3 (`vendor/lkh3-official/LKH`), academic/non-commercial
use; tours generated by us are marked as such and are not claimed to be
published results. This library is for research use only.
