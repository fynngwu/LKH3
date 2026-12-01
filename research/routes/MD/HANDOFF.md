# HANDOFF — M-D (dynamics & topology of TSP solution space)

- **Route:** M-D (`math-dyn` in registry; this block's owner `route-md`)
- **Shared task:** `task-10`
- **Status:** **measured and published.** Sweep done (n = 6..10, exhaustive), records
  D-MD-001..005, E-MD-001/002, C-MD-001/002, X-MD-001 written. Engine green.
- **Date:** 2026-12-02 (end of block 3)

## Current math problem (next block)

Everything below `n <= 10` is now exact and recorded. The live questions are the *growth*
questions: does `K` leave `{1..6}` for uniform instances, and does the barrier
`beta_max` grow, at `n = 11`? Exhaustive `n = 11` (`|X_11| = 1,814,400`) is the smallest
decisive experiment and is feasible (n = 10 took 20 min with 24 uniform seeds, so ~30–40
min at n = 11 for the full family set, or ~5 min for uniform alone).

## Established (published, unreviewed)

- **D-MD-001** `X_n`, 2-opt move graph `G_n`, fixed move order, `M = C(n,2) - n`.
- **D-MD-002** best/first-improvement maps with `TIE_EPS = 1e-12`, attractors, basins,
  entropy, optimal-basin mass, depth, basin connectedness.
- **D-MD-003** double bridge = single alternating 8-cycle; kick set exact; `H_n`,
  `self_loop_frac`, spectral gap. **`|Kick(t)|` = 15/91/292/702/1425 for n = 6..10, the
  same for every tour, and NOT `2*C(n,4)` nor `C(n,4)`.**
- **D-MD-004** WITHDRAWN (was "kick-graph distance", which is not a barrier).
- **D-MD-005** barrier height `beta(a,b)`; verified vs brute force.
- **E-MD-001** exact landscape statistics, n = 6..10, 5 families.
- **E-MD-002** barriers vs kick distance (distance carries no information).
- **C-MD-001** basins are connected in `G_n` (exact n ≤ 10, no counterexample).
- **C-MD-002** convex position ⇒ `K = 1` at the optimum; `K` is operator-invariant.
- **X-MD-001** C-draft-1 (exponential K on uniform) and C-draft-2's decay half refuted.

## The two engine bugs (both found and fixed this block — read before trusting old numbers)

1. **Kick enumerator/selftest** — directed-edge counting (the predecessor's report),
   *plus* an order-only generator that could never produce an interleaving, *plus* a
   wrong `2*C(n,4)` premise. Replaced by the exact single-8-cycle test and exact
   enumeration. `--selftest --selftest-n 6,7,8` green.
2. **`descent_map` floating-point ties** — `gain > 0` with no tolerance while asserting
   at `1e-12`; on tie-heavy families two distinct tours differ by 1.8e-15, so
   first-improvement took non-improving steps and the assertion fired. One `TIE_EPS`
   constant now governs both. **Any sweep predating this fix is void.**

## Exact position / how to reproduce

```
cd /home/wufy/projects/LKH3
taskset -c 11 .venv/bin/python tsp/routes/md_dyn/descent.py --selftest --selftest-n 6   # engine+kick+barrier
taskset -c 11 .venv/bin/python tsp/routes/md_dyn/descent.py --selftest --selftest-n 7
taskset -c 11 .venv/bin/python tsp/routes/md_dyn/descent.py --n 6,7,8,9            # 39 s
taskset -c 11 .venv/bin/python tsp/routes/md_dyn/descent.py --n 6,7,8,9,10         # 19 min 37 s
taskset -c 11 .venv/bin/python tsp/routes/md_dyn/aggregate.py                      # tables
```

Outputs: `data/{descent,transition,barrier}_stats.csv`, `data/agg_*.csv`,
`data/SUMMARY.md`, `data/instances.json`, `data/raw/*.npz`, `data/raw/*_barrier.npy`.

## Key numbers (use these; do not re-derive)

| quantity | value |
|---|---|
| `\|X_n\|` (n=6..10) | 60 / 360 / 2520 / 20160 / 181440 |
| `M = C(n,2)-n` (n=6..10) | 9 / 14 / 20 / 27 / 35 |
| `\|Kick(t)\|` (n=6..10) | 15 / 91 / 292 / 702 / 1425 |
| uniform mean `K` (24 seeds, n=6..10) | 1.13 / 1.29 / 1.75 / 1.58 / 2.04 |
| uniform optimal-basin mass | 0.967 / 0.947 / 0.835 / 0.886 / 0.838 |
| collinear `K` | exactly `2^(n-3)`, all attractors optimal |
| circle & circle_jitter | `K = 1` at the optimum, every n |
| basins disconnected | **0 of 300** instance cells |
| `K_best != K_first` | **0 of 150** instances |
| kick-graph mean distance | 1.00–1.31 (max 2) |
| `beta_max` (n=6..10) | 0.015 / 0.021 / 0.038 / 0.034 / 0.033 |

## Failed methods / dead ends (do not retry)

- Geometric cut-and-splice kick construction: ten variants tried, all failed silently
  (only re-orderings produced; shared-endpoint splicing; duplicate-label collapse
  destroying closure; wrap-around arc tuples used out of cyclic order; "pairwise
  non-adjacent 4-cuts", which do not exist for n ≤ 9). The exact 8-cycle test over `X_n`
  is simpler *and* correct; it is what the code uses.
- Barrier as "excess above `max(c(a),c(b))` with zero floor": returns negative barriers on
  collinear/clustered instances. Use raw cost heights (D-MD-005).
- Transition-graph diameter as a landscape descriptor: 0–2 everywhere, uninformative.

## Obstacles

None scientific. Only wall-clock: the full n = 6..10 sweep is ~20 min and must stay a
single pinned process.

## Must-read files

`research/MATHEMATICS_PROGRAM.md`, `research/registry.md`, this file,
`research/routes/MD/REPORT.md` (**note: §1 first paragraphs of D-MD-004 are stale — the
record is withdrawn**), `research/notes/md-dyn.md` (full block log),
`tsp/routes/md_dyn/descent.py`, `tsp/routes/md_dyn/aggregate.py`.

## Next concrete steps

1. Exhaustive `n = 11` for uniform only (fast), then all families: does `K` exceed 6?
2. Promote C-MD-002 Part B to a lemma (`L-MD-*)` — the one-line proof is in the record.
3. Get V review of D-MD-001..005 and E-MD-001/002; the `selftest` commands above are the
   audit script.
4. A barrier statistic at `n = 11..12` on a sampled neighbourhood for the funnel →
   multi-funnel question.
