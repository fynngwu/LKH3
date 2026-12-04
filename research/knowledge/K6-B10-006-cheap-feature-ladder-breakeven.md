# K6-B10-006 — Cheap-feature ladder and the selector break-even formula

- **Domain:** algorithm selection (feature cost accounting)
- **Route:** B10
- **Owner:** b10-mlselect
- **Date:** 2026-12-04
- **Status:** deep-dive (design; consumes S1, no re-implementation)
- **Maturity:** textbook (the accounting) / research-frontier (the TSP-specific ladder)
- **Modules:** CLASSIFY, SELECT, BUDGET
- **Scores:** gain=3 match=5 scope=5 overhead=1 difficulty=2 maturity=3 novelty=3 cheap=5 → priority=16
  (gain 3 + match 5 + maturity 3 + cheap 5 + novelty 3 = 19; − overhead 1 − difficulty 2 = 16)
- **Sources:**
  - `tsp/features/extract.py` (read this session, in-repo): `Feature(name, func, cost_class,
    needs_coordinates, doc)`; cost classes `A | B | C | D` (line comment `cost_class: str  # A | B |
    C | D`); 44 `@_register` sites as of 13:10 on 2026-12-04; registry introspection used by the
    selftest (`FEATURES` dict, `{len(FEATURES)} features registered`), CLI `--tsp/--out/--selftest`.
  - `research/routes/S1/NOTES.md` (read): all geometric features are emitted in units of the point-set
    diameter; kNN goes through `cKDTree.query(..., workers=1)` in chunks; no `n × n` matrix above
    `n = 5000`; EXPLICIT instances get matrix-only features.
  - `research/routes/S1/BRIEF.md` — S1's cost classes: `A` = `O(n log n)` and < 0.1 s at `n = 10k`,
    `B` = `O(n log n)` but seconds, `C` = `O(n k)` with `k ≈ 32`, `D` = heavier, optional.
  - `research/algorithm_eval_protocol.md` §B (budget definition: anytime cost from stdout events,
    post-budget improvements never count) — the basis of the break-even formula.

## 1. Origin problem and history

SATzilla and its successors spend part of the per-instance time budget on feature extraction before
deciding; whether that is worth it has always been an accounting question, not a learning question.
`[LIT-UNVERIFIED]` Xu et al. (SATzilla) and Hutter et al. (algorithm selection) treat feature cost as
a first-class term; this record makes it explicit as a formula.

## 2. Core mechanism and data structure

Let `T_B` = the per-instance budget (60 s), `c_f` = wall time to compute the selector's feature vector
(class A + shared kNN work, one process), `c_m` = model inference (µs), `δ` = mean relative saving
from selecting correctly (LOIO gap, ppm), `σ` = seed-noise floor (ppm), `p` = probability the selector
is right in the cells where entries differ.

The selector *pays* for itself iff the solver time it frees up recovers more than its saving loses:

`ΔE = p·δ·(T_B − c_f − c_m) − (cost of the residual solver time at T_B − c_f) ≥ ρ`

writing cost at budget `B` as `C(B)`, and using that solver cost is roughly logarithmic in time
(`C(B) ≈ C∞ + α/B^β`, anytime-curve view, `[HYP]` for LKH), the selector must satisfy

`C(T_B − c_f) ≤ C(T_B)·(1 − (1−p)·δ) − σ`

Simplified break-even (linear-in-log anytime approximation, the form to use operationally):

**`c_f / T_B ≤ p · δ / (β · (1 − p) · δ + β)` ≈ `p · δ / β`** for small `δ`

with `β` the local log-slope of the anytime curve. The operational reading: **the feature budget may
consume at most the same fraction of the wall clock as the selector recovers.** Two consequences:

1. At 60 s, an S1 class-A feature vector (target < 0.1 s at `n = 10k`, i.e. < 0.17 %) is affordable
   for any `p·δ/β` above ~0.2 %.
2. At 1 s the same vector costs > 10 % — **the selector must be switched off**, not made faster.

## 3. Why it wins

Because it converts "learn a model" into "spend at most what you earn", which is the only honest
framing when the baseline solver is strong (here: zero measured wins in five rounds). It also
explains why the programme's frequent failure mode (a predictor "worth" 1 % but costing 3 % of the
budget) looks successful in offline experiments.

## 4. Complexity

Feature cost is S1's, not ours: class A `O(n log n)` (kNN, MST-free), class B `O(n log n)` at
seconds, class C `O(nk)`, class D optional. Model inference `O(F)` with `F ≤ 10`.

## 5. Implementations

S1: `tsp/features/extract.py` — the only feature extractor this route will call. Command it exposes
(per S1 brief): `python -m tsp.features.extract --tsp <path> --out <json>`. We export the feature
*ordering* only; the arithmetic is S1's.

## 6. Preconditions and known limitations

1. S1's cost classes are a *taxonomy*, not yet measured per instance; until `TABLE_ROUND6.md` exists
   the ladder below is nominal.
2. Feature vectors are scaled by the diameter (S1 NOTES) — fine for `n`-invariance, but it means
   absolute-scale features (`nn_mean_raw`) must not be used in a selector that must also work at
   `n = 50k`.
3. EXPLICIT instances lack coordinates → `needs_coordinates` features are `null`; the ladder must
   include a matrix-only tier or the selector will crash on 17 of 111 TSPLIB instances.

## 7. TSP sub-problem match

`CLASSIFY`: compute the ≤ 10 features; `SELECT`: pick the library entry; `BUDGET`: subtract `c_f`
from the solver budget (`T_B − c_f`), which itself changes the solver's anytime position and must be
done identically for selector and fixed-algorithm control (otherwise the comparison is confounded).

## 8. Transfer: whole algorithm or mechanism only

`mechanism`: the accounting rule and the feature ordering. The feature *values* are S1's.

## 9. Target instance families

`n` from 1k to 50k; Euclidean, GEO, ATT and EXPLICIT (matrix-only tier).

## 10. Integration with LKH or our stack

Wrapper `tsp/libsel/select.py`: (1) call `tsp.features.extract` with the chosen subset, (2) model
predict, (3) launch the solver with `T_B − c_f`, logging both `c_f` and the resulting
`cost_at_budget` to `meta.json` under the harness schema. The feature time is *inside* the budget,
never outside it.

## 11. Expected gain and its source

`[HYP]` A 10-feature class-A model recovers 30–60 % of the LOIO gap on the current 5-entry library,
which is ≤ 200 ppm — i.e. **at most ~120 ppm**, below the seed-noise floor measured so far. The
honest conclusion is that the selector is worth building only once a library exists whose LOIO gap
exceeds ~1 000 ppm.

## 12. Expected cost

`c_f` target: < 0.1 s at `n = 10k` (S1 class A), < 0.5 s at `n = 50k` if kNN is chunked; model < 1 ms.
Repeated once per instance — amortisable across the seed ladder, which is itself an accounting trap:
the eval protocol's per-process feature recomputation makes `c_f` per seed.

## 13. Minimal falsifiable experiment

| item | value |
|---|---|
| instances | u5k, rec (pr2392), pcb3038 (dev) |
| control | same solver, same wall budget, no features (default choice = best fixed entry) |
| measure | (i) `c_f` by S1 cost class, (ii) `cost_at_budget(T_B − c_f) − cost_at_budget(T_B)` |
| threshold | net (saving − cost) > 0 on ≥ 2 of 3 instances with a library whose LOIO gap ≥ 1 000 ppm |
| cost estimate | ≤ 20 CPU-minutes + S1's table |
| artifact | `tsp/routes/r6_b10/data/feature_ladder.json` |

## 14. Prior TSP attempts

`F4-RK-*` (14 edge-rank features) and `F4-*` (~30 feature records) measured features at seed-noise
level *inside* LKH's decision loop; they did not account for feature time against the result. The
per-instance selection view is new here. `E5-A5-001` is the standing warning: a plausible predictor
(spectral energy) lost to plain edge count.

## 15. Risks and kill criteria

1. `c_f` is 1–2 s at `n = 50k` (class B features leak in) → selector eats > 3 % of budget; drop to
   class A only.
2. Feature/model correlates with instance *family* but the winning entry is family-independent →
   p ≈ 1/|library|, no gain.
3. Watch out for the feature-extraction cost being paid *outside* the budget in the harness — that
   would reproduce the "free baking" asymmetry the protocol forbids (EAX CPU-clock cutoff).
