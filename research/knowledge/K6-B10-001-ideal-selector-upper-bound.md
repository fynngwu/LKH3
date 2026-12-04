# K6-B10-001 — Ideal-selector upper bound over a solver library (the SELECT quantity and its estimator)

- **Domain:** algorithm selection (per-instance algorithm selection, SATzilla lineage)
- **Route:** B10
- **Owner:** b10-mlselect
- **Date:** 2026-12-04
- **Status:** deep-dive (measured on existing data)
- **Maturity:** textbook (the estimator) / production (the field's practice)
- **Modules:** SELECT, CLASSIFY
- **Scores:** gain=3 match=5 scope=4 overhead=1 difficulty=2 maturity=4 novelty=3 cheap=5 → priority=17
  (gain 3 + match 5 + maturity 4 + cheap 5 + novelty 3 = 20; − overhead 1 − difficulty 2 = 17)
- **Sources:**
  - `research/**/meta.json` inventory read this session (in-repo data, [MEASURED] side):
    command `OMP_NUM_THREADS=1 .venv/bin/python -m tsp.routes.r6_b10.libsel_bound`,
    artifact `tsp/routes/r6_b10/data/libsel_bound.json` (git-ignored).
  - `https://github.com/automl/auto-sklearn` (page fetched; **README text did not render under the
    fetch**, so it supports only that the project exists and is the AutoML/portfolio lineage — no
    numbers taken). The metadata-learning / portfolio-selection idea from that family is
    `[LIT-UNVERIFIED]` (Feurer et al., NeurIPS 2015, from the citation block in its README).

## 1. Origin problem and history

Algorithm selection became a subfield when SAT solvers proliferated: no single solver won on all
families, but the *best solver for a given instance* was stable enough to be predicted from cheap
instance features. SATzilla is the canonical system; AutoML carried the idea into pipeline selection
(portfolio + meta-features). `[LIT-UNVERIFIED]` Xu, Hutter, Hoos, Leyton-Brown, JAIR 2008 for
SATzilla; Feurer et al. 2015 for auto-sklearn portfolio selection. The object of study is almost
always the same triple: (instance, feature vector, per-solver cost) → pick.

## 2. Core mechanism and data structure

For a library `L` of `k` algorithms and an evaluation protocol with instances `i` and budgets `B`:

- **Cost matrix** `C[i, a]` = cost of algorithm `a` on instance `i` at budget `B` (here:
  `cost_at_budget` from `meta.json`, mean over seeds).
- **Per-cell oracle**: `C*(i) = min_{a in L} C[i, a]`.
- **Selector** `s: features(i) → a`; its cost is `C[i, s(i)]`.
- **Selector gap** `G(s) = mean_i (C[i, s(i)] / C*(i) − 1)`.
- **Fixed-algorithm baseline** `a* = argmin_a mean_i C[i,a]`; gap `G(a*)`.
- **Ideal-selector upper bound (oracle gap headroom)** `H = G(a*) − 0 = G(a*)`: the fraction of
  the fixed baseline's gap that *any* selector could remove if it identified the per-cell winner.
- **LOIO oracle** (leave-one-instance-out): pick `a` on all instances but `i`, evaluate on `i`;
  this is the estimate of *how much a perfect per-instance classifier would have earned* on data it
  has not seen. `LOIO > 0` means the winner varies by instance (there is something to predict);
  `LOIO ≈ 0` means the best fixed algorithm is already the per-instance winner.

Data needed per cell: **one verified `cost_at_budget` per (instance, budget, seed, library entry)**,
from the same solver wrapper and the same budget definition (`tsp/harness.py` streaming logs). The
estimator is then a pivot table plus two min-reductions.

## 3. Why it wins

The bound separates two questions that are routinely conflated: *is there anything to select* (the
oracle gap) and *can we select it* (the LOIO gap). If the oracle gap is at the seed-noise floor,
the whole SELECT module is dead regardless of the model — that is the analogue of
`E4-RK-001`'s degree-2 ceiling, one level up. The potential function is simple: every instance's
cost is bounded below by `C*(i)`, so the only place a selector can earn is in the cells where a
non-default library entry wins.

## 4. Complexity

- Building the table: `O(#cells × k)` from JSON. Trivial.
- LOIO: `O(#instances² × k)`. Trivial down to thousands of instances.
- The real cost is the **data**: `#instances × #budgets × #seeds × k` solver runs. At 60 s each and
  `k = 4`, a 10-instance dev × 3 budgets × 3 seeds = 360 runs ≈ 6 CPU-hours.

## 5. Implementations

In-repo probe: `tsp/routes/r6_b10/libsel_bound.py` (`analyse()` computes mean gap, single best,
LOIO, per-cell winners, and a seed-stability check). No third-party code needed; the estimator is
~150 lines. auto-sklearn (fetched page) and SMAC3 (`K6-B10-004`) are the production systems for the
*selector* half, not for this estimator.

## 6. Preconditions and known limitations

1. **Cells must be comparable**: same wrapper, same budget definition, same seed meaning, same
   verification. EAX runs record `cost_at_budget` under a CPU-clock cutoff with startup excluded
   (`algorithm_eval_protocol.md` §B); LKH runs under wall time. Mixing them is the programme's
   "four conventions" error mode.
2. **n range**: EAX is only comparable at `n ≤ ~11k` (protocol §B). At `n > 11k` the library has
   one entry and the oracle gap is 0 by construction.
3. **Ex-post selection**: `a*` chosen on the evaluation cells is optimistic. The LOIO number is the
   honest one and must be reported alongside.
4. **Seed noise**: with one seed per cell the winner is indistinguishable from the runner-up; the
   gap must exceed the seed-noise floor measured on ≥2 seeds (`K6-B10-011`).

## 7. TSP sub-problem match

`SELECT` exactly, and `CLASSIFY` as its feature half: choose, for an instance and a wall budget,
which solver/configuration to run. What it computes: one discrete decision per (instance, budget)
cell.

## 8. Transfer: whole algorithm or mechanism only

`whole` at the level of the estimator; `mechanism` at the level of the selector (the mechanism that
survives is "estimate the oracle and subtract the seed noise before believing any selection gain").

## 9. Target instance families

All families where the library has ≥2 comparable entries with a measured non-zero spread. On the
current data that is `sd_dev` (n 1291–2392, 5 entries) and the `r1sched` grid (see §13).

## 10. Integration with LKH or our stack

A `tsp/libsel/` module that reads `tsp/runs/**/meta.json` (the same loader as the probe), emits a
cost matrix, and writes a selector-comparison table. It plugs in at the *harness* level, not inside
`SRC/`.

## 11. Expected gain and its source

`[MEASURED]` on B1 (four instances, 10 s, 2 seeds, library = {LKH-alpha, LKH-quadrant, LKH-kick,
EAX-mixed, EAX-top1}): mean gap of the single best fixed entry 196 ppm; per-seed winners changed on
2 of 4 instances; the cell spread is up to ~31 000 ppm, i.e. *dominated by the kick config*, not by
the EAX/LKH choice. Therefore the oracle gap is ≤ 196 ppm *within this library*, and most of it is
seed noise. `[HYP]` The gain physically available from SELECT is bounded by the gap between the best
and second-best library entries at the chosen budget, measured per cell; anything above that is a
new solver, not a selector.

## 12. Expected cost

Selector cost = feature extraction (S1 class A features, see `K6-B10-006`) + model inference
(`O(F)` per instance, negligible). The *accounting* cost is the training set: each new library entry
costs `#dev instances × #budgets × #seeds` runs.

## 13. Minimal falsifiable experiment

| item | value |
|---|---|
| data | existing `tsp/runs/**/meta.json` (195 files) — no new runs |
| command | `OMP_NUM_THREADS=1 .venv/bin/python -m tsp.routes.r6_b10.libsel_bound` |
| artifact | `tsp/routes/r6_b10/data/libsel_bound.json` |
| instance IDs | A1: fnl4461, pcb3038, u5k (1 s); A2: u5k (60 s); A3: pr1002 (1 s); B1: d1291, fl1400, nrw1379, pr2392 (10 s, 2 seeds) |
| control | single best fixed entry (the baseline every selector must beat) |
| threshold | SELECT is worth a prototype only if `LOIO gap − seed-noise floor ≥ 100 ppm` on ≥ 6 instances |

## 14. Prior TSP attempts

The programme has `tsp/harness.py` `best-of-{LKH,EAX} portfolio oracle` in the eval protocol
(`algorithm_eval_protocol.md` §B) but **no measured oracle table** anywhere in `research/`. Searched
`research/` for "oracle", "portfolio", "selection": only protocol text. The library required to
measure it did not exist — that is the finding this record acts on.

## 15. Risks and kill criteria

1. Library entries are not comparable (different time definitions) → every gap is an artefact.
2. Seed noise ≥ the oracle gap → selection is unlearnable; stop.
3. The library collapses to one entry at the target `n ≥ 10k` (EAX not applicable) → the oracle gap
   is 0 by construction; stop selecting and spend the CPU on the solver.
