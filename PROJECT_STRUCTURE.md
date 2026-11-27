# Project structure — LKH-3 research (Phase 1)

## Three trees, three purposes

| tree | path | what it is | used for |
|---|---|---|---|
| **reference** | `vendor/lkh3-official/` | LKH-3.0.6 behaviour recovered from the c4v4 tree with all `CAVA_*` fork code removed (`scripts/build_reference_lkh3.py`). Builds clean, contains no `cava_` symbol, reproduces TSPLIB optima. | the baseline every number in the report is relative to |
| **fork** | `vendor/c4v4/lkh3/` | c4v4/LKH3 as published (official + CAVA penalty cache, cost cache, asymmetric Flip) | the "existing accelerated version" comparison |
| **instrumented** | build output of `src/lkhinstr/` (see below) | reference tree + counter/profiling hooks, built separately | diagnosing where time goes |

The official distribution host was unreachable from this machine, and the copy
published inside NeuroLKH does not link (NeuroLKH moved official globals into
`LKH.h`). See `docs/adr/0001-reference-lkh3-tree.md` for the full provenance
argument and the behavioural checks that justify calling the reference tree
"official behaviour".

## Python package (`src/lkhbench/`)

| module | responsibility |
|---|---|
| `instances.py` | parse TSPLIB/CVRPLIB/Homberger files, distance semantics, **independent** objective + feasibility check |
| `lkh.py` | build parameter files, invoke LKH-3, decode its `penalty_cost` objective, read solutions |

## Directory map

```
scripts/     fetch_instances.py, fetch_bks_tables.py, build_reference_lkh3.py, runners
src/lkhbench/    Python library (no CLI side effects on import)
tests/       pytest suite; expected values trace to published optima / spec text
experiments/ instances.json (manifest, dev/val/test split), experiment definitions
data/raw/    original downloaded instance + solution files, untouched
data/runs/   one directory per run (params, log, solution, environment)
reports/     phase reports
docs/        research notes, ADRs, this file
```
