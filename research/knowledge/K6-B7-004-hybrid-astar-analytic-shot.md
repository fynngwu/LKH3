# K6-B7-004 — Hybrid A* and the analytic shot: search a cheap abstraction, finish with an exact repair on the free part

- **Domain:** robotics, path planning (kinodynamic / continuous-state search)
- **Route:** B7
- **Owner:** b7-robotics
- **Date:** 2026-12-04
- **Status:** deep-dive
- **Maturity:** production (Stanford Junior, DARPA Urban Challenge 2007; open implementations)
- **Modules:** LOCAL, SUBSOLVE, RESTORE, MERGE
- **Scores:** gain=4 match=3 scope=4 overhead=2 difficulty=2 maturity=4 novelty=4 cheap=4 → priority=4+3+4+4+4−2−2=15
- **Sources:**
  - https://ai.stanford.edu/~ddolgov/papers/dolgov_gpp_stair08.pdf — Dolgov, Thrun, Montemerlo, Diebel, *Practical Search Techniques in Path Planning for Autonomous Driving*. Supported verbatim: "a variant of the well-known A* search algorithm, applied to the 3D kinematic state space of the vehicle, but with a modified state-update rule that captures the continuous state of the vehicle in the discrete nodes of A*"; "Hybrid-state A* is not guaranteed to find the minimal-cost solution, due to its merging of continuous-coordinate states that occupy the same cell"; the two admissible heuristics and "the maximum of the two can be used"; "the Reed-Shepp path is then checked for collisions … and the children node is only added to the tree if the path is collision-free"; "for computational reasons, it is not desirable to apply the Reed-Shepp expansion to every node … we used a simple selection rule"; the second phase "uses conjugate gradient (CG) descent to locally improve the quality of the solution, producing a path that is at least locally optimal, but usually attains the global optimum as well".
  - https://raw.githubusercontent.com/karlkurzer/path_planner/master/README.md — open implementation (KTH RCV, master's thesis 2016); supported: "Sampling in continuous space with 72 different headings per cell (5° discretization)", "Constrained Heuristic — nonholonomic without obstacles", "Unconstrained Heuristic — holonomic with obstacles", "Dubin's Shot".
  - https://raw.githubusercontent.com/karlkurzer/path_planner/master/src/algorithm.cpp — supported: `ompl::base::DubinsStateSpace`, `ompl::base::ReedsSheppStateSpace`, and `dubinsShot()` which samples the analytic path and **returns nullptr on the first collision** (the whole shot is discarded, not shortened).
  - https://raw.githubusercontent.com/ompl/ompl/main/LICENSE — "The Open Motion Planning Library (OMPL) is released as Open Source under the terms of a 3-clause BSD license" (fetched verbatim).
  - No licence file was found at `raw.githubusercontent.com/karlkurzer/path_planner/master/LICENSE` or `.../license` (404 both, fetched); its licence is **unknown to us** and it must not be vendored until checked.

## 1. Origin problem and history

Grid A* on a car assumes the car can occupy any cell centre and move straight to any neighbour — the
path is piecewise linear and undrivable.  Continuous A* would need an infinite branching factor.
Hybrid A* keeps A*'s grid as a *pruning structure* but stores, per cell, the continuous pose that
reached it, and expands by simulating a kinematic model (`[LIT]`).  It was fielded on Junior in the
2007 Urban Challenge (`[LIT]`, abstract).  The mechanism that matters here is the **analytic
expansion**: instead of extending the search one small move at a time to a far-away goal, try to
*finish* the path with one exact, closed-form solution (Dubins/Reeds–Shepp curve) and use it as one
child — provided it is feasible.

## 2. Core mechanism and data structure

```
search state:  cell index c = (x, y, theta / cell_size)  ->  continuous pose p
expansion:     simulate a few control actions -> successor poses (all mapping to cells)
               PLUS, for selected nodes: an ANALYTIC SHOT
                    solve the restricted subproblem exactly  (Dubins/Reeds-Shepp: the
                    holonomic-free shortest path between pose and goal ignoring obstacles)
                    validate it against the world (collision check per sampled point)
                    if valid: the resulting pose is a child with the shot's exact cost
               the heuristics are max(h_nonholonomic, h_holonomic_with_obstacles)
post-process:  the returned path is then refined by a numeric optimiser (CG descent in the paper;
               in the open implementation, a Dubins/Reeds-Shepp connection)
```

Two independent ideas are visible in the code and the paper: (a) **abstraction ≠ objective** — the
cell-grid is used only to discard duplicates, the cost is the continuous path cost; (b) **exact
repair on the easy part** — the shot solves a *relaxation* (no obstacles) exactly and then *checks* it
against the thing the relaxation dropped.

## 3. Why it wins

Because the remaining problem is nearly always easy but the search pays a per-step price for the
unconstrained tail.  In the open implementation the analytic shot is free of search: one closed-form
curve + a collision sweep.  `[LIT]` the paper notes the first heuristic "provided close to an
order-of-magnitude improvement in the number of nodes expanded over the straightforward 2D
Euclidean-distance cost" — so the *heuristic* half is where the paper's measured gain is; the shot is
a correctness/latency device.

## 4. Complexity

Closed-form Dubins/Reeds–Shepp: constant work, `O(L/step)` collision checks.  Heuristic: one
dynamic-programming sweep per goal (or a 160×160 grid per the paper's footnote), reused for all
queries after translation/rotation (`[LIT]`: "it can be fully pre-computed offline and then translated
and rotated to match the current goal").  Search: bounded by cells × headings; the paper is explicit
that optimality is lost through cell merging (`[LIT]`).

## 5. Implementations

- `karlkurzer/path_planner` (C++, ROS, KTH master's thesis; **licence not retrievable** — 404 on both
  licence paths) — use as an algorithm reference only.
- OMPL (**3-clause BSD**, fetched) provides Dubins/Reeds–Shepp state spaces and the path simplifier;
  vendoring OMPL for the analytic-geometry part is licence-clean.
- Stanford's Urban Challenge planner: no public repository found.

## 6. Preconditions and known limitations

The transfer needs (i) a **relaxation that is exactly solvable** and (ii) a **cheap validity test**
that is a superset of the real constraint ("collision check" ↔ "does the tour stay a tour").  On the
TSP the relaxation analogue must be a problem whose optimum we can compute in closed form *on the free
part* — this is the hard part: the free part on tour space is itself NP-hard.  The strongest relaxation
we have in hand that is *not* NP-hard on a window is the **2-opt/Or-opt restricted window** solved
exactly by DP or by branch-and-bound at n ≤ 15–20 (`SUBSOLVE`), and the exact-1-tree / Held–Karp lower
bound relaxation (`B3`, `B4` own those).  A second precondition: merging continuous states into cells
loses optimality, so the analogue must *not* claim optimality of the abstract search.

## 7. TSP sub-problem match

`LOCAL` + `RESTORE`: the concrete mechanism is **"analytic shot" = exact re-solve of the free segments
of a damaged tour**.  After a kick, the tour consists of 4 long old-contiguous pieces and 4 re-links.
Instead of running a cold descent, Hybrid-A*-style:
1. treat the 4 pieces as *abstract states* (cell = segment), the re-links as moves;
2. try to finish each piece with an exact "shot" (e.g. a 3-opt/Or-opt exact solve on the piece's two
   end windows, or an exact re-optimisation of a segment of ≤ 15 nodes);
3. validate the shot against the full tour cost (the "collision check" analogue);
4. accept the shot as a descent step if it improves.

This is a *different* object from the closed exact-window-LNS line (`PRIOR_COVERAGE` VLSI/EDA,
0 ppm): that line optimised an arbitrary window; here the window is the **free part of a kicked
tour**, which the probe (`D6-B7-001`) shows to be 1–4 long pieces whose boundaries are the only
structurally forced ones.

## 8. Transfer: mechanism

`mechanism`.  The paper's two heuristics (`max` of an abstract-constrained and an
obstacle-aware bound) have no tour analogue in hand; what transfers is the **shot + validation**
pattern, which is exactly the "relax exactly, then check against the real world" discipline LKH's
`FilteredGain` already uses in a much cruder form.

## 9. Target instance families

`[HYP]` largest value where a cold descent is expensive and the damage is structurally local: the
kick families with 4 cut points (all), especially `fnl4461`-type uniform with more segments kept
intact (probe: 0.42 n dirty at n = 4461 vs 1.0 n at n = 1002 — the larger n benefits *more*, a
prediction that would be falsified if the effect reverses at 5k–20k).

## 10. Integration with LKH or our stack

`LOCAL`: inside `LinKernighan()`'s descent loop, as an alternative to the `BestMove` chain when a
kick's 4 cut points are known: run an exact Or-opt/3-opt solve on windows anchored at the cut points.
Interface: needs the kick's cut points to survive into the trial (LKH's `KSwapKick`/`KickType`
machinery), plus a small exact sub-solver (`SUBSOLVE`) — both already exist in our stack
(`tsp/mathtools/exact.py`, `enumerate.py`).

## 11. Expected gain and its source

`[HYP]` Source of gain: **cheaper trials in the post-kick phase** (fewer node examinations) and
**better tours** in the rare case where the exact window finds a move the greedy chain misses.
Bracket: 0–1 % fewer node examinations per trial for 10–40 % of trials; tour-quality gain 0–100 ppm.
Falsified if measured node examinations per trial improve by < 5 % on 6 dev instances.

## 12. Expected cost

Per shot: exact window solve of size ≤ 20 ≈ `O(2^20)` worst case (too much) — practically a
3-opt/Or-opt enumeration over the window's boundary nodes ≈ microseconds to tens of microseconds;
the exact `n ≤ 15` DP is `O(2^15 · 15²) ≈ 7 M` ops, ~ms (too heavy inside a trial, acceptable at cut
points only).  Memory: negligible.

## 13. Minimal falsifiable experiment

| item | value |
|---|---|
| design | in the standalone probe harness (`tsp/routes/r6_b7/`), add the shot: after the kick, solve each piece's boundary window exactly (≤ 12 nodes) and accept if it improves; compare with the 30-move 2-opt descent |
| instances | `pr1002`, `fnl4461`, `pcb3038` (reference tours verified by `scripts/verify_reference_tours.py`; the d1291 alarm was retracted, see REPORT.md) |
| control | same kicks, the recorded 2-opt descent |
| threshold | the shot+2-opt campaign's `c_after` is lower than 2-opt alone on ≥ 60 % of 32 seeds and never higher than +300 ppm |
| cost | ≤ 20 min standalone |
| artifact | `tsp/routes/r6_b7/` |

## 14. Prior TSP attempts

- Closed: exact-window LNS (0 ppm, `PRIOR_COVERAGE`), Or-opt/2-opt local search (libraries), **Hybrid
  A\* as a search algorithm**: `[LIT-UNVERIFIED]` it has no known TSP analogue in the literature we
  fetched; the field's own "hybrid" is `Hybrid Genetic Search` (Vidal), which is unrelated.
- Searched "hybrid A* TSP", "Dubins TSP", "analytic expansion TSP": found none (repository +
  fetched sources only).  `[LIT-UNVERIFIED]` in the domain report §9.
- Note: `karlkurzer`'s implementation does **not** contain the CG post-optimisation that the paper
  describes; its "shot" is the Dubins connection returned as a child.  So the CG half of the paper
  has no open implementation we verified — relevant if we wanted to copy the second phase
  (trust-region / SCP core belongs to B4, not here).

## 15. Risks and kill criteria

1. **The free part is not easy** — if the window solve is as hard as the original, the mechanism is
   just LNS with a different window; kill.
2. **The validation kills the shots** — if < 10 % of shots survive (analogue of "first collision
   discards the whole shot", `algorithm.cpp` `dubinsShot`), the overhead dominates; kill.
3. **No difference from a plain 30-move descent** — kill at < 5 % node-examination gain.

## 16. Probe

No separate probe; the kick instrument of D6-B7-001 is the natural harness for §13 and is left
ready for the block-2 prototype.
