# A7 BRIEF — Equivalent solutions, re-meshing and search platforms

**Question (Q5):** does topological migration among near-equal-cost tours, which
keeps the good structure, create search exits that a random kick does not?

**Mandatory next steps (exact enumeration first, n = 5..9)**
1. Build the **zero-gain graph**: vertices = tours achieving the optimum (or all
   tours within ε of it); edges = admissible 2-opt (and separately 3-opt,
   Or-opt) moves with gain exactly 0. Report: number of optima, number and size
   of connected components, and whether components are connected under 2-opt
   alone vs only under 3-opt. **Do not assume equal cost implies connectivity.**
2. **Barrier structure:** between two chosen optima (or a local optimum and the
   global optimum), compute the exact minimax barrier height over the undirected
   move graph of a declared family, plus a path achieving it. Compare family
   {2-opt}, {2-opt,3-opt}, {Or-opt}. Note: `tsp/mathtools/` has `enumerate.py`
   (all tours, all local optima, descent maps) and `local.py`; reuse, do not
   rewrite.
3. **Controlled migration experiment** (no LKH needed; use exact descent from
   `enumerate.all_local_optima` / a deterministic 2-opt+Or-opt descent):
   from one fixed local optimum, at a fixed number of moves, compare
   (a) random double bridge, (b) zero-gain structural change, (c) lowest-cost
   structural change, (d) backbone-preserving perturbation, (e) controlled random
   walk inside the near-equivalent set. Measure: probability of returning to the
   same local optimum, of reaching a different one, of reaching a strictly
   better one, and the distribution of final costs. Use ≥ 200 seeds per cell and
   report a paired comparison. This is a *combinatorial* experiment; no timing
   claims.
4. Only if (3) shows a real effect: state the mechanism (which invariant is
   preserved) and the falsifiable prediction for a real solver. If there is no
   effect, record the negative result and explain why (e.g. descent from a
   zero-gain neighbour re-enters the same basin by construction).

**Deliverables:** `E5-A7-*` (zero-gain census, migration table),
`T5-A7-*` (barrier/minimax facts), `X5-A7-*` (equal cost, disconnected),
`ALG5-A7-001` only if (3) is positive, code in `tsp/routes/r5_a7/`.
