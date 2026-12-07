# E7-A9-001 — AMSO at equal end-to-end budget: 0 wins, 53 ties/DNFs, 1 loss against LKH

- **Type:** Empirical Finding
- **Route:** R7A9
- **Owner:** Lead
- **Date:** 2026-12-07
- **Status:** numerically-supported (80 cells, 4 instances, 2 budgets, 2 seeds, all
  tours verified; dev split only — **no claim about the frozen test set**)
- **Strength:** numerical
- **Provenance:** [ORIGINAL]
- **Review:** unreviewed
- **Dependencies:** ALG7-A9-001, E7-A5-001, E7-A3-001, E7-A1-001

## Statement

Setting: instances eil101 (n=101), u500 (uniform, n=500, seed 42), c1k
(clustered n=1000, seed 14), u1k (uniform n=1000, seed 12); budgets `B ∈ {5, 10}`
s; seeds 1, 2; `m = 8` fragments; `warm_share = 0.50`, `polish_share = 0.40`;
single core; primary metric `cost_at_budget`.

| arm | cells | mean ppm | median | min | max | W | L | T | DNF | sign-test p |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `amso_rand` | 16 | +0.0 | +0.0 | 0.0 | 0.0 | 0 | 0 | 16 | 0 | 1.000 |
| `amso_inc` | 16 | +1.9 | +0.0 | 0.0 | +30.2 | 0 | 1 | 15 | 0 | 1.000 |
| `amso_disp` | 16 | +1.9 | +0.0 | 0.0 | +30.2 | 0 | 1 | 15 | 0 | 1.000 |
| `amso_cons` | 16 | — | — | — | — | 0 | 0 | 5 | **11** | — |

**There is no cell in which AMSO beats LKH.** The ties are structural: the warm-up
stage is LKH at `warm_share·B`, the DP stage provably cannot improve a converged
tour (E7-A5-001), and the polish stage returns LKH to the same tour. The single
loss (c1k, B=5, seed 1: 1 125 430 vs 1 125 396, +30.2 ppm) is the warm-up share
being spent on a tour that LKH would have improved further with the full budget.

The `cons` arm is the informative one: it spends `K-1` short LKH runs *inside* the
budget before any compression exists, and DNFs in **11 of 16** cells — it never
reaches a verified tour inside `B`. This is E7-A3-001's budget argument showing up
as DNFs rather than as ppm.

## Assumptions

Dev split; LKH-3.0.6 default configuration; `TIME_LIMIT` as budget with the
protocol's grace on both arms; `cost_at_budget` reconstructed from each arm's own
timestamped stage trace (LKH's from its `TRACE_LEVEL=1` stream, AMSO's from its
`stages` list). Nothing here uses a reference optimum or a BKS as input.

## Motivation

The round's hypothesis is a performance claim, so it has to be tested as one:
equal wall budget, end-to-end accounting, verified tours, paired by
(instance, budget, seed), every cell reported.

## Evidence

```
OMP_NUM_THREADS=1 R7_INSTS=eil101,u500,c1k,u1k R7_BUDGETS=5,10 R7_SEEDS=1,2 \
  R7_SOURCES=inc,rand,disp,cons R7_M=8 \
  taskset -c 17 .venv/bin/python tsp/runs/r7_a9/run_main.py
.venv/bin/python -m tsp.routes.r7_a9.analyze
```
→ `tsp/runs/r7_a9/results/main.csv`, `main_table.md` (per-cell detail with wall
times), `main.log`. Every row passes `harness.check_tour`; `analyze.py` skips a
cell it cannot pair.

## Limitations (read before quoting)

* **The ties carry little information.** Four of the five rows are "LKH with a
  budget split", and at `B = 10` on n = 1000 LKH converges from either share, so
  ties are the expected outcome, not evidence of a working mechanism.
* **The instances are too easy for this question.** u500 and c1k are converged by
  LKH inside 3–7 s; the regime where a compression could matter (a warm-up that
  is *far* from converged, with a coarse solve that is *still* cheap) requires
  `n` in the 5 000–20 000 range at budgets of a few seconds, which the host's
  1–3 GB of free RAM did not allow in this round.
* One budget pair, two seeds, one `m`; no `min_frac < 1.0` consensus arm; no
  multi-core comparison. The frozen test split was not touched.
