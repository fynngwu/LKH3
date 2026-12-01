# F4 — large-n decomposition: boundary-repair hypothesis is not supported (preliminary)

Route: R4 (large-n hierarchical decomposition), owner `large-n`. Status: **AUXILIARY /
preliminary** — one instance, one seed, one variant. Not a validated proposition; recorded
so the programme does not repeat the experiment as if it were open.

## Proposition (as tested, then rejected as stated)

**H4 (original hypothesis).** For geometric divide-and-conquer TSP constructions, most of
the excess cost over a good tour sits on *cell-boundary* (cross-cell) edges, so repairing
the boundary (2-opt/Or-opt over cross-cell edges) is the dominant improvement mechanism.

**Observed.** False on the one measured instance: the improved tour has a *larger*
cross-cell cost share than the construction. The dominant repair is intra-cell, not
boundary.

## Evidence (raw)

Instance `tsp/instances/generated/u20k.tsp` (uniform, n=20 000, box 1e5 x 1e5, EUC_2D).
Solver `tsp/solvers/large_n/bin/large_n --variant kd --k 10 --cell 32 --budget 10 --seed 1`,
pinned `taskset -c 15`, verified by independent Python recomputation (permutation + length).
Run dir `tsp/runs/largen/ours/u20k/10s/seed1/`.

| phase | cost | wall | cross-cell cost share |
|---|---|---|---|
| kd-bisection construction (NN+2-opt leaves, bottom-up 2-opt merges) | 12 263 012 | 0.044 s | **12.89 %** |
| + 2-opt/Or-opt local search | 10 970 130 | 0.073 s | — |
| + 9.4 s double-bridge ILS (final, verified) | **10 705 935** | 9.60 s total | **24.52 %** |

Cross-cell cost share = fraction of tour cost carried by edges whose two endpoints lie in
different leaves of a fixed median-split (kd) partition with the same granularity as the
construction cells (`--cell 32`, 1024 leaves). Definition is independent of the solver's
own merge decisions, so construction and final tour are comparable.

Derived numbers: construction is 14.5 % above the final 10 s tour; local search alone takes
10.6 % off in 73 ms; ILS adds 2.4 %. The share of cost on cell boundaries rises from 12.9 %
to 24.5 % while total cost falls by 12.7 %; hence the removed cost must be overwhelmingly
*intra-cell* (equivalently, boundary repair cannot be where the construction's excess cost
lives).

## Why this makes sense (mechanism, stated as an argument not yet tested)

1. A bottom-up merge construction that joins sibling cell tours through their single best
   cross-edge 2-opt reconnection is biased to avoid cross-cell edges: it can always find a
   fairly short crossing pair, so the construction looks "boundary-clean". That is a
   *construction-induced* property, not a structural law of tours.
2. Inside a 32-node cell the tour is only NN + exhaustive 2-opt on that cell; it is far from
   the optimum of the cell's induced subproblem and is not informed by which cell faces are
   entered/exited. The residual error sits on the first and last edges of each cell path —
   these are short in absolute terms (so they cost little boundary share) but there are many
   of them and their pattern is wrong.
3. A good tour crosses a fine cell boundary *often* (each cell is entered/left several
   times) and pays a large share of its length there; hence a boundary-averse construction
   has an abnormally low cross share, and global 2-opt/Or-opt is free to raise it.

## Counterexamples / falsifiers observed

- One measured instance only. The direction may flip for clustered instances (c20k), where
  cell boundaries coincide with sparse regions and crossing edges are cheap. Not tested.
- Cross-share definition depends on partition granularity and on the (non-tour-invariant)
  kd partition; a tour-optimal partition would give a different number. Only the
  construction/final *comparison under the same partition* is meaningful.

## Dependencies

- Depends on nothing in the programme; independent of R1/R2/R3/R5/R6.
- Fused solver: this is a negative result for "boundary repair as the fused mechanism" at
  large n; it does not forbid using a geometric construction as a *budget-cheap initial
  tour* (that part did work: 44 ms construction, verified tour inside a 10 s budget).

## Applicability / limits

- Applies to: coordinate TSP instances, n >= 10^4, wall budgets short enough that LKH-3
  default cannot finish preprocessing (measured: preprocessing > 25 s at n=5k and > 9 min
  CPU at n=20k under load; no trial before the time limit). In that window a verified
  geometric tour wins by default; it is a scheduling/preprocessing-gap win, **not** a
  quality win.
- Quality of the one measured result: 10 705 935 at n=20k, ~6 % above the BHH asymptotic
  estimate 0.7124*sqrt(n*A) ~ 1.007e7, i.e. far from LKH-quality. Long-budget LKH wins.
- Not tested: EAX (O(n^2) memory, not run at n>=20k), other variants (`hilbert`, `nn`), cell
  size / candidate size sweeps, clustered structure, n=50k/100k, and the
  `INITIAL_TOUR_FILE` LKH hybrid (the most promising fusion test; never run).

## What would falsify the conclusion

A cell-size sweep on u20k/c20k showing that at some cell granularity the construction's
excess cost is boundary-dominated (cross-share of the excess cost >> 50 %), or that
boundary-restricted repair alone recovers most of the 12.7 % gap. Not run (route stopped by
programme pivot).
