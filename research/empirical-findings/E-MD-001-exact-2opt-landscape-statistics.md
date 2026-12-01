# E-MD-001 — Exact 2-opt landscape statistics on all of X_n, n = 6..10

- **Type:** Empirical Finding
- **Route:** M-D
- **Owner:** route-md
- **Date:** 2026-12-02
- **Status:** numerically-supported
- **Strength:** numerical (exhaustive in the state space; not a proof for general `n`)
- **Provenance:** [ORIGINAL] this exact sweep and its statistics. The observation that
  the attractor *set* does not depend on the descent operator is a consequence of the
  fixed-point characterisation (D-MD-002) and is elementary, but it is verified here
  exhaustively and was not previously recorded in this KB.
- **Review:** unreviewed
- **Dependencies:** D-MD-001, D-MD-002, D-MD-003

## Statement

**Scope.** Euclidean TSP instances with `n` in {6, 7, 8, 9, 10} and coordinates in
`[0,1)^2` (unit scale, so costs are `O(sqrt(n))`), from five deterministic families;
**every** tour in `X_n` is enumerated (`|X_n| = 60, 360, 2520, 20160, 181440`), so each
statement below is exact for the stated instance set — not a sample.

*F1 (attractor count).* For **uniform random** Euclidean instances,
`K` stays in `{1, 2, 3, 4, 5, 6}` for every `n <= 10`, with means

| n | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|
| mean K (uniform, 24 seeds) | 1.13 | 1.29 | 1.75 | 1.58 | 2.04 |
| K distribution (best-imp.) | 1:21, 2:3 | 1:17, 2:7 | 1:12, 2:7, 3:4, 4:1 | 1:14, 2:6, 3:4 | 1:11, 2:8, 3:2, 5:2, 6:1 |

`K` grows far more slowly than exponentially; 58 % of uniform instances at n = 9 and
46 % at n = 10 have `K = 1` (a single 2-opt attractor), and `K` never exceeds 6.

*F2 (operator invariance of the attractor set).* For **every** instance and every
`n <= 10`, the best-improvement and first-improvement maps have the **same attractors**
(same set, same count, same `K`) — verified row by row in `data/descent_stats.csv`,
where the `best` and `first` rows of each instance always report identical
`K_attractors`, `n_opt_attractors` and `n_multi_component_basins`. Basin *sizes* differ.

*F3 (optimal-basin mass).* On uniform instances the mass of the optimal basin never
drops below 0.83 at any `n <= 10`: means 0.967, 0.947, 0.835, 0.886, 0.838 for n = 6..10.
There is no monotone decay.

*F4 (convex position ⇒ unimodal).* For regular polygons and jittered polygons
(convex position, Euclidean), `K = 1` and the unique attractor is the optimum
(`optimal_basin_mass = 1.000`) for every `n <= 10` and both operators.

*F5 (degenerate 1-D geometry ⇒ exponential).* For collinear instances (points on a
line, exact ties), `K = 2^(n-3)` exactly: 8, 16, 32, 64, (128 at n=10) for n = 6..10,
for both seeds and both operators, and **all** attractors have the optimal cost
(`optimal_basin_mass = 1.000`).

*F6 (basins are connected).* `n_multi_component_basins = 0` and
`basin_connected_frac = 1.0` in **all 300 rows** of the sweep (every instance, every
`n <= 10`, both operators): every basin is a **connected** induced subgraph of the
2-opt move graph `G_n`.

*F7 (transition graph).* The double-bridge attractor transition graph (D-MD-003) is
**connected** in all 150 instances; its diameter is 0–2 and therefore
uninformative. The self-loop (kick-failure) fraction does not decrease with `n`.

## Assumptions

Euclidean, unit-scale coordinates in `[0,1)^2`; tie tolerance `TIE_EPS = 1e-12`
(D-MD-002) — **essential**: with `eps = 0` the collinear attractor count changes
(32 instead of 64 at `collinear_n9_s0`). Family definitions and seeds are fixed in
`gen_instances()` and recorded in `data/instances.json`. Results are for the exact
2-opt descent dynamics on the **full** tour space with the fixed move order of
D-MD-001; they do not transfer to candidate-list-restricted or don't-look-bit local
search, whose move graph is not `G_n`.

## Motivation

This is the small-`n` exact ground truth for every dynamical claim in M-D, and the
control against which large-`n` or heuristic statements must be compared. It settles
three questions that were open drafts (C-draft-1, C-draft-2, and the
basin-connectivity conjecture) and gives the `K`, mass and barrier scales needed to
interpret any search experiment.

## Derivation

Estimators are the definitions of D-MD-002; no modelling assumptions are made. The
statistic `K` is exact per instance because all of `X_n` is enumerated and the
descent maps are deterministic. Means over seeds are literal arithmetic means of
those exact values (no sampling error in `K` itself; the "uncertainty" is only over
the instance draw, and at 24 seeds the seed-to-seed variation of `K` dominates: at
n = 9, 14/24, 6/24, 4/24 give 1, 2, 3).

## Evidence

**Reproduction.**

```
cd /home/wufy/projects/LKH3
taskset -c 11 .venv/bin/python tsp/routes/md_dyn/descent.py --n 6,7,8,9      # 39 s
taskset -c 11 .venv/bin/python tsp/routes/md_dyn/descent.py --n 6,7,8,9,10   # + ~5 min
taskset -c 11 .venv/bin/python tsp/routes/md_dyn/aggregate.py
```

Cost (single core, single process, pinned): n = 6..9 = **39 s**; the full n = 6..10
run took **19 min 37 s** (uniform has 24 seeds/n and `|X_10| = 181 440`). Peak RSS ≤ 300 MB. No hidden sampling: the state space is generated, not searched.

**Instances.** `gen_instances(n)`: `uniform` × 24 seeds (`default_rng(10_000n + s)`),
`circle` (regular polygon, angle offset 0.123456789), `circle_jitter` (radius jitter
`0.02*N(0,1)`), `collinear` × 2 seeds (`default_rng(30_000n + s)`), `clustered` × 2
seeds (`default_rng(40_000n + s)`). Full coordinates: `data/instances.json`.

**Artifacts.** `data/descent_stats.csv` (300 rows = 150 instance/operator cells at
n ≤ 10), `data/transition_stats.csv` (150 rows), `data/barrier_stats.csv`,
`data/agg_descent.csv`, `data/agg_transition.csv`, `data/SUMMARY.md`,
`data/raw/<instance>_<op>.npz` (per-tour root, cost, depth), `data/raw/*_barrier.npy`.

**Code path.** `tsp/routes/md_dyn/descent.py` (`run_instance`, `descent_map`,
`attractor_roots`, `descent_depths`, `basin_connectivity`, `transition_graph`,
`graph_stats`); `tsp/routes/md_dyn/aggregate.py`. Engine cross-checked against an
independent naive implementation (`--selftest`, n = 6, 7, 8, all PASS).

**Why F6 is not trivial.** A descent path from `S` to its attractor is *not* a path
inside `Bas(a)` in `G_n` in any obvious way: descent steps strictly decrease cost, but
the basin as a set contains tours at all costs and its internal edges are not
restricted to decreasing steps. F6 says the induced subgraph is nonetheless
connected — an empirical fact about these landscapes, checked exhaustively, not a
consequence of the definitions.

## Counterexamples

Refuted in the course of this work (recorded as X-MD-001):
* **C-draft-1** ("uniform `K(n)` grows at least exponentially; optimal-basin mass
  decays to 0") — refuted by F1/F3: `K <= 6` and mass `>= 0.83` at every `n <= 10`.
  Exponential growth *is* real, but only on collinear geometry (F5).
* **C-draft-2, decay half** ("`self_loop_frac` decreases with `n`") — refuted by F7:
  on collinear it increases monotonically (0.067 → 0.092 → 0.105 → 0.118 → 0.129),
  on uniform it is flat (≈0.59–0.70 for `K > 1` rows).

Survived: basin connectivity (F6), transition-graph connectivity (F7).

## Status

Numerically supported, exact for `n <= 10` on the stated 60 instance cells (n ≤ 9);
2026-12-02. Not a theorem: no `n`-independent argument is offered for F1, F5 or F6.

## Dependencies

D-MD-001, D-MD-002, D-MD-003, D-MD-005. Feeds C-MD-001 (basin connectivity),
C-MD-002 (operator invariance / convex unimodality), X-MD-001 (refutations).

## Implications

* **Uniform Euclidean TSP 2-opt landscapes are nearly unimodal at small `n`** — a
  single attractor in most instances, holding ≥ 83 % of tour space. Any mechanism that
  relies on multi-basin structure (restarts, population diversity, basin hopping) has
  nothing to exploit at these sizes on this landscape.
* **Convex position kills multi-basin structure entirely** (F4): a convex-position
  instance is a single funnel.
* **`K` is operator-independent** (F2), so measuring `K` with either operator is safe;
  what differs between operators is *basin mass*, not structure.
* **Basin connectivity (F6) justifies bump-and-restratify within a basin**: moving
  between two tours of the same basin never requires crossing a barrier, since a
  basin-internal path exists in `G_n` (though not necessarily a descending one).

## Open Questions

* Does F1 continue (`K <= 4`) at `n = 11, 12`? Exhaustive enumeration stops being
  feasible (`|X_11| = 1.8e6` is still enumerable; `n = 12` at 2e7 is borderline), so
  the decisive experiment is `n = 11` exhaustive.
* Is F4 a theorem? (Convex position ⇒ 2-opt landscape has one attractor.) Known to be
  false for general position at larger `n`; the smallest `n` where a convex-position
  instance has `K > 1` would be the refutation.
* Does F6 fail for some `n` or family? Not at `n <= 10` over 60 instance cells.

## Review Notes

*(awaiting V review)*
